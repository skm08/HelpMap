from rest_framework import serializers
from .models import District, HelpCategory, HelpRequest, Comment, HelpOffer, AbuseReport

class DistrictSerializer(serializers.ModelSerializer):
    class Meta: model = District; fields = ["code", "name_en", "name_bn", "division", "center_latitude", "center_longitude"]
class CategorySerializer(serializers.ModelSerializer):
    class Meta: model = HelpCategory; fields = ["id", "name_en", "name_bn", "slug", "icon", "color"]
class CommentSerializer(serializers.ModelSerializer):
    display_name = serializers.SerializerMethodField()
    class Meta: model = Comment; fields = ["id", "display_name", "content", "intent", "created_at"]
    def get_display_name(self, obj) -> str: return obj.display_name or "Anonymous"
class PublicRequestSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    district = DistrictSerializer(read_only=True)
    comment_count = serializers.IntegerField(read_only=True)
    class Meta:
        model = HelpRequest
        fields = ["public_id", "title", "description", "category", "district", "upazila", "address", "requester_name", "contact_method", "public_latitude", "public_longitude", "status", "created_at", "updated_at", "image", "comment_count"]
        read_only_fields = fields
class RequestCreateSerializer(serializers.ModelSerializer):
    district_code = serializers.CharField(write_only=True)
    category_slug = serializers.SlugField(write_only=True)
    latitude = serializers.DecimalField(max_digits=9, decimal_places=6, write_only=True, required=False)
    longitude = serializers.DecimalField(max_digits=9, decimal_places=6, write_only=True, required=False)
    class Meta:
        model = HelpRequest
        fields = ["title", "description", "district_code", "category_slug", "upazila", "address", "requester_name", "contact_method", "private_contact_data", "latitude", "longitude"]
    def validate_title(self, value):
        if len(value.strip()) < 8: raise serializers.ValidationError("Use at least 8 characters.")
        return value.strip()
    def validate_district_code(self, value):
        if not District.objects.filter(code=value, active=True).exists():
            raise serializers.ValidationError("Select a valid district.")
        return value
    def validate_category_slug(self, value):
        if not HelpCategory.objects.filter(slug=value, active=True).exists():
            raise serializers.ValidationError("Select a valid category.")
        return value
    def validate_description(self, value):
        if len(value.strip()) < 20: raise serializers.ValidationError("Please describe the situation in at least 20 characters.")
        return value.strip()
    def validate(self, attrs):
        lat, lon = attrs.get("latitude"), attrs.get("longitude")
        if (lat is None) != (lon is None): raise serializers.ValidationError("Latitude and longitude must be supplied together.")
        if lat is not None and not (20 <= float(lat) <= 27 and 88 <= float(lon) <= 93): raise serializers.ValidationError("Location must be within Bangladesh.")
        attrs["district"] = District.objects.get(code=attrs.pop("district_code"))
        attrs["category"] = HelpCategory.objects.get(slug=attrs.pop("category_slug"), active=True)
        return attrs
class CommentCreateSerializer(serializers.ModelSerializer):
    class Meta: model = Comment; fields = ["display_name", "content", "intent"]
    def validate_content(self, value):
        if len(value.strip()) < 3: raise serializers.ValidationError("Comment is too short.")
        return value.strip()
class OfferCreateSerializer(serializers.ModelSerializer):
    class Meta: model = HelpOffer; fields = ["display_name", "message", "private_contact_data", "consent_to_share"]
class ReportSerializer(serializers.ModelSerializer):
    class Meta: model = AbuseReport; fields = ["target_type", "target_id", "reason", "description"]

class PublicStatsSerializer(serializers.Serializer):
    active_requests = serializers.IntegerField()
    receiving_help = serializers.IntegerField()
    resolved_requests = serializers.IntegerField()
    districts_with_requests = serializers.IntegerField()
    comments = serializers.IntegerField()

class OfferSummarySerializer(serializers.Serializer):
    offers = serializers.IntegerField()

class ManagementSerializer(serializers.Serializer):
    public_id = serializers.UUIDField(required=False)
    title = serializers.CharField(required=False)
    description = serializers.CharField(required=False)
    status = serializers.CharField(required=False)
    address = serializers.CharField(required=False)
    upazila = serializers.CharField(required=False, allow_blank=True)
    requester_name = serializers.CharField(required=False, allow_blank=True)
    contact_method = serializers.CharField(required=False)
    private_contact_data = serializers.CharField(required=False, allow_blank=True)
    updated_at = serializers.DateTimeField(required=False)
