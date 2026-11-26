from django.contrib import admin
from .models import District, HelpCategory, HelpRequest, Comment, HelpOffer, AbuseReport, AuditLog

@admin.action(description="Publish selected requests")
def publish_requests(modeladmin, request, queryset):
    for obj in queryset:
        obj.moderation_status = "published"; obj.save(update_fields=["moderation_status", "updated_at"])
        AuditLog.objects.create(actor=request.user, action="publish_request", target=str(obj.public_id))
@admin.action(description="Hide selected requests")
def hide_requests(modeladmin, request, queryset):
    for obj in queryset:
        obj.status = "hidden"; obj.save(update_fields=["status", "updated_at"])
        AuditLog.objects.create(actor=request.user, action="hide_request", target=str(obj.public_id))
@admin.register(HelpRequest)
class HelpRequestAdmin(admin.ModelAdmin):
    list_display = ("title", "district", "category", "status", "moderation_status", "created_at")
    list_filter = ("status", "moderation_status", "district", "category", "created_at")
    search_fields = ("title", "description", "public_id", "district__name_en")
    readonly_fields = ("public_id", "management_token_hash", "created_at", "updated_at")
    actions = (publish_requests, hide_requests)
    fieldsets = (("Public request", {"fields": ("public_id", "title", "description", "category", "district", "upazila", "address", "requester_name", "contact_method", "image", "status", "moderation_status")}), ("Restricted location and contact", {"classes": ("collapse",), "fields": ("private_contact_data", "exact_latitude", "exact_longitude", "location_visibility_consent", "management_token_hash")}), ("Timestamps", {"fields": ("created_at", "updated_at", "expires_at", "resolved_at")}))
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        AuditLog.objects.create(actor=request.user, action="edit_request" if change else "create_request", target=str(obj.public_id), metadata={"status":obj.status,"moderation_status":obj.moderation_status})
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("request", "display_name", "intent", "moderation_status", "created_at")
    list_filter = ("moderation_status", "intent", "created_at")
    search_fields = ("content", "display_name", "request__title")
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        AuditLog.objects.create(actor=request.user, action="moderate_comment" if change else "create_comment", target=str(obj.pk), metadata={"moderation_status":obj.moderation_status})
@admin.register(AbuseReport)
class ReportAdmin(admin.ModelAdmin): list_display = ("target_type", "target_id", "reason", "status", "created_at"); list_filter = ("status", "reason", "target_type"); search_fields = ("target_id", "description")
@admin.register(HelpOffer)
class OfferAdmin(admin.ModelAdmin): list_display = ("request", "display_name", "consent_to_share", "created_at"); search_fields = ("request__title", "message")
@admin.register(District)
class DistrictAdmin(admin.ModelAdmin): list_display = ("name_en", "name_bn", "division", "active"); search_fields = ("name_en", "name_bn")
@admin.register(HelpCategory)
class CategoryAdmin(admin.ModelAdmin): list_display = ("name_en", "slug", "active", "sort_order"); list_editable = ("active", "sort_order")
@admin.register(AuditLog)
class AuditAdmin(admin.ModelAdmin): list_display = ("actor", "action", "target", "timestamp"); readonly_fields = ("actor", "action", "target", "timestamp", "metadata")
