import uuid
from django.db import models
from django.utils import timezone

class District(models.Model):
    code = models.CharField(max_length=16, unique=True)
    name_en = models.CharField(max_length=100, unique=True)
    name_bn = models.CharField(max_length=100, blank=True)
    division = models.CharField(max_length=100, blank=True)
    center_latitude = models.DecimalField(max_digits=9, decimal_places=6)
    center_longitude = models.DecimalField(max_digits=9, decimal_places=6)
    active = models.BooleanField(default=True)
    def __str__(self): return self.name_en

class HelpCategory(models.Model):
    name_en = models.CharField(max_length=80)
    name_bn = models.CharField(max_length=80, blank=True)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=40, default="HeartHandshake")
    color = models.CharField(max_length=7, default="#00B8A9")
    active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    def __str__(self): return self.name_en

class HelpRequest(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        OFFERED = "help_offered", "Help Offered"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"
        HIDDEN = "hidden", "Hidden"
    class Moderation(models.TextChoices):
        PUBLISHED = "published", "Published"
        REVIEW = "review", "Needs Review"
        REJECTED = "rejected", "Rejected"
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, db_index=True)
    title = models.CharField(max_length=140)
    description = models.TextField(max_length=5000)
    category = models.ForeignKey(HelpCategory, on_delete=models.PROTECT, related_name="requests")
    district = models.ForeignKey(District, on_delete=models.PROTECT, related_name="requests")
    upazila = models.CharField(max_length=100, blank=True)
    address = models.CharField(max_length=240)
    requester_name = models.CharField(max_length=80, blank=True)
    contact_method = models.CharField(max_length=12, choices=[("phone","Phone"),("email","Email"),("link","External link"),("none","No public contact")], default="none")
    private_contact_data = models.CharField(max_length=300, blank=True)
    exact_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    exact_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    public_latitude = models.DecimalField(max_digits=9, decimal_places=6)
    public_longitude = models.DecimalField(max_digits=9, decimal_places=6)
    location_visibility_consent = models.BooleanField(default=False)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.OPEN, db_index=True)
    moderation_status = models.CharField(max_length=16, choices=Moderation.choices, default=Moderation.PUBLISHED, db_index=True)
    management_token_hash = models.CharField(max_length=64)
    image = models.ImageField(upload_to="requests/%Y/%m/", blank=True)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    class Meta: ordering = ["-created_at"]; indexes = [models.Index(fields=["district", "status", "moderation_status"]), models.Index(fields=["category", "created_at"])]
    def __str__(self): return self.title

class Comment(models.Model):
    class Intent(models.TextChoices):
        GENERAL = "general", "General"
        HELP = "help", "I can help"
        SUGGESTION = "suggestion", "Suggestion"
        REFERRAL = "referral", "Referral"
        CLARIFICATION = "clarification", "Clarification"
    request = models.ForeignKey(HelpRequest, on_delete=models.CASCADE, related_name="comments")
    display_name = models.CharField(max_length=80, blank=True)
    content = models.TextField(max_length=2000)
    intent = models.CharField(max_length=20, choices=Intent.choices, default=Intent.GENERAL)
    moderation_status = models.CharField(max_length=16, choices=HelpRequest.Moderation.choices, default=HelpRequest.Moderation.PUBLISHED, db_index=True)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    class Meta: ordering = ["created_at"]

class HelpOffer(models.Model):
    request = models.ForeignKey(HelpRequest, on_delete=models.CASCADE, related_name="offers")
    display_name = models.CharField(max_length=80, blank=True)
    message = models.CharField(max_length=1000)
    private_contact_data = models.CharField(max_length=300, blank=True)
    consent_to_share = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

class AbuseReport(models.Model):
    target_type = models.CharField(max_length=16, choices=[("request","Request"),("comment","Comment")])
    target_id = models.CharField(max_length=40)
    reason = models.CharField(max_length=32, choices=[("spam","Spam"),("unsafe","Unsafe content"),("privacy","Privacy concern"),("false","False or misleading"),("other","Other")])
    description = models.CharField(max_length=1000, blank=True)
    status = models.CharField(max_length=16, choices=[("pending","Pending"),("reviewed","Reviewed"),("dismissed","Dismissed")], default="pending", db_index=True)
    created_at = models.DateTimeField(default=timezone.now)
    reviewed_at = models.DateTimeField(null=True, blank=True)

class AuditLog(models.Model):
    actor = models.ForeignKey("auth.User", null=True, blank=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=64)
    target = models.CharField(max_length=100)
    timestamp = models.DateTimeField(default=timezone.now)
    metadata = models.JSONField(default=dict, blank=True)
