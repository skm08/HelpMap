import hashlib, secrets
from django.db.models import Count, Q
from django.utils import timezone
from django.shortcuts import get_object_or_404
from rest_framework import generics, status, filters
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from drf_spectacular.utils import extend_schema
from .models import District, HelpCategory, HelpRequest, Comment, HelpOffer, AbuseReport
from .serializers import DistrictSerializer, CategorySerializer, PublicRequestSerializer, RequestCreateSerializer, CommentSerializer, CommentCreateSerializer, OfferCreateSerializer, ReportSerializer, PublicStatsSerializer, OfferSummarySerializer, ManagementSerializer

def visible_requests():
    return HelpRequest.objects.filter(moderation_status="published").exclude(status__in=["hidden","closed"]).select_related("district", "category").annotate(comment_count=Count("comments", filter=Q(comments__moderation_status="published")))

class DistrictList(generics.ListAPIView):
    queryset = District.objects.filter(active=True).order_by("name_en"); serializer_class = DistrictSerializer; permission_classes = [AllowAny]; pagination_class = None
class CategoryList(generics.ListAPIView):
    queryset = HelpCategory.objects.filter(active=True).order_by("sort_order", "name_en"); serializer_class = CategorySerializer; permission_classes = [AllowAny]
class RequestList(generics.ListCreateAPIView):
    serializer_class = PublicRequestSerializer; permission_classes = [AllowAny]; search_fields = ["title", "description", "district__name_en", "address"]; ordering_fields = ["created_at"]; ordering = ["-created_at"]; throttle_scope = "posts"
    def get_throttles(self): return [ScopedRateThrottle()] if self.request.method == "POST" else super().get_throttles()
    def get_serializer_class(self): return RequestCreateSerializer if self.request.method == "POST" else PublicRequestSerializer
    def get_queryset(self):
        qs = visible_requests()
        for key, field in [("district", "district__code"), ("category", "category__slug"), ("status", "status"), ("upazila", "upazila")]:
            value = self.request.query_params.get(key)
            if value: qs = qs.filter(**{field: value})
        return qs
    def create(self, request, *args, **kwargs):
        serializer = RequestCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = secrets.token_urlsafe(32)
        data = serializer.validated_data
        district = data["district"]
        lat, lon = data.pop("latitude", None), data.pop("longitude", None)
        obj = HelpRequest.objects.create(**data, public_latitude=district.center_latitude, public_longitude=district.center_longitude, exact_latitude=lat, exact_longitude=lon, management_token_hash=hashlib.sha256(token.encode()).hexdigest())
        result = PublicRequestSerializer(obj, context=self.get_serializer_context()).data
        result["management_token"] = token
        return Response(result, status=status.HTTP_201_CREATED)
class RequestDetail(generics.RetrieveAPIView):
    serializer_class = PublicRequestSerializer; permission_classes = [AllowAny]; lookup_field = "public_id"
    def get_queryset(self): return visible_requests()
class CommentList(generics.ListCreateAPIView):
    serializer_class = CommentSerializer; permission_classes = [AllowAny]; throttle_scope = "comments"
    def get_throttles(self): return [ScopedRateThrottle()] if self.request.method == "POST" else super().get_throttles()
    def get_serializer_class(self): return CommentCreateSerializer if self.request.method == "POST" else CommentSerializer
    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False): return Comment.objects.none()
        return Comment.objects.filter(request__public_id=self.kwargs["public_id"], request__moderation_status="published", moderation_status="published").order_by("created_at")
    def perform_create(self, serializer):
        request_obj = get_object_or_404(visible_requests(), public_id=self.kwargs["public_id"])
        serializer.save(request=request_obj)
class OfferCreate(generics.CreateAPIView):
    serializer_class = OfferCreateSerializer; permission_classes = [AllowAny]; throttle_classes = [ScopedRateThrottle]; throttle_scope = "offers"
    def perform_create(self, serializer):
        request_obj = get_object_or_404(visible_requests(), public_id=self.kwargs["public_id"])
        obj = serializer.save(request=request_obj)
        if request_obj.status == "open": request_obj.status = "help_offered"; request_obj.save(update_fields=["status", "updated_at"])
class ReportCreate(generics.CreateAPIView):
    serializer_class = ReportSerializer; permission_classes = [AllowAny]; throttle_classes = [ScopedRateThrottle]; throttle_scope = "comments"
@extend_schema(responses=PublicStatsSerializer)
@api_view(["GET"])
@permission_classes([AllowAny])
def public_stats(request):
    base = HelpRequest.objects.filter(moderation_status="published")
    active = base.filter(status__in=["open","help_offered"])
    return Response({"active_requests": active.count(), "receiving_help": base.filter(status="help_offered").count(), "resolved_requests": base.filter(status="resolved").count(), "districts_with_requests": active.values("district_id").distinct().count(), "comments": Comment.objects.filter(moderation_status="published").count()})

def capability_request(request, public_id):
    token = request.headers.get("Authorization", "").removeprefix("Bearer ")
    obj = get_object_or_404(HelpRequest, public_id=public_id)
    if not token or not secrets.compare_digest(obj.management_token_hash, hashlib.sha256(token.encode()).hexdigest()): return None
    return obj
@extend_schema(request=ManagementSerializer, responses=ManagementSerializer)
@api_view(["GET", "PATCH"])
@permission_classes([AllowAny])
def manage_request(request, public_id):
    obj = capability_request(request, public_id)
    if obj is None: return Response({"detail":"Invalid management capability."}, status=403)
    if request.method == "GET":
        return Response({"public_id":str(obj.public_id),"title":obj.title,"description":obj.description,"status":obj.status,"address":obj.address,"upazila":obj.upazila,"requester_name":obj.requester_name,"contact_method":obj.contact_method,"private_contact_data":obj.private_contact_data})
    for key in ["title","description","address","upazila","requester_name","contact_method","private_contact_data"]:
        if key in request.data: setattr(obj, key, request.data[key])
    if "status" in request.data:
        if request.data["status"] not in ["open","resolved","closed"]: return Response({"detail":"Unsupported status."}, status=400)
        obj.status = request.data["status"]
        if obj.status == "resolved": obj.resolved_at = timezone.now()
    obj.save()
    return Response({"status":obj.status,"updated_at":obj.updated_at})

@extend_schema(responses=OfferSummarySerializer)
@api_view(["GET"])
@permission_classes([AllowAny])
def offer_summary(request, public_id):
    count = HelpOffer.objects.filter(request__public_id=public_id).count()
    return Response({"offers": count})
