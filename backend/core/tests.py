import hashlib
from django.test import TestCase
from rest_framework.test import APIClient
from .models import District, HelpCategory, HelpRequest, Comment

class PublicApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.district = District.objects.create(code="d1", name_en="Dhaka", center_latitude=23.8, center_longitude=90.4)
        self.category = HelpCategory.objects.create(slug="food", name_en="Food")
    def request(self):
        return HelpRequest.objects.create(title="Need food supplies", description="We need basic food supplies for a family of four.", category=self.category, district=self.district, address="Mirpur", management_token_hash=hashlib.sha256(b"private-token").hexdigest(), public_latitude=23.8, public_longitude=90.4, exact_latitude=23.81, exact_longitude=90.41, private_contact_data="01700000000")
    def test_public_detail_hides_precise_location_and_private_contact(self):
        obj = self.request()
        response = self.client.get(f"/api/v1/requests/{obj.public_id}/")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("exact_latitude", response.data)
        self.assertNotIn("private_contact_data", response.data)
        self.assertNotIn("management_token_hash", response.data)
    def test_anonymous_request_creation_returns_one_time_capability(self):
        response = self.client.post("/api/v1/requests/", {"title":"Need food supplies","description":"We need basic food supplies for a family of four.","category_slug":"food","district_code":"d1","address":"Mirpur","private_contact_data":"01700000000","latitude":"23.810000","longitude":"90.410000"})
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["management_token"])
        self.assertNotIn("private_contact_data", response.data)
        self.assertNotIn("exact_latitude", response.data)
    def test_anonymous_comment_is_stored_and_returned(self):
        obj = self.request()
        response = self.client.post(f"/api/v1/requests/{obj.public_id}/comments/", {"content":"I can bring some groceries.", "intent":"help"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Comment.objects.count(), 1)
        self.assertEqual(self.client.get(f"/api/v1/requests/{obj.public_id}/comments/").data["results"][0]["display_name"], "Anonymous")
    def test_management_capability_required_to_resolve(self):
        obj = self.request()
        bad = self.client.patch(f"/api/v1/requests/{obj.public_id}/manage/", {"status":"resolved"})
        self.assertEqual(bad.status_code, 403)
        good = self.client.patch(f"/api/v1/requests/{obj.public_id}/manage/", {"status":"resolved"}, HTTP_AUTHORIZATION="Bearer private-token")
        self.assertEqual(good.status_code, 200)
        obj.refresh_from_db()
        self.assertEqual(obj.status, "resolved")
    def test_offer_updates_request_without_resolving(self):
        obj = self.request()
        response = self.client.post(f"/api/v1/requests/{obj.public_id}/offers/", {"message":"I can help with a grocery drop."})
        self.assertEqual(response.status_code, 201)
        obj.refresh_from_db()
        self.assertEqual(obj.status, "help_offered")
