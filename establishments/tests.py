from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Establishment

PW = "StrongPass123!"


class EstablishmentTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("boss", "boss@example.com", PW)
        self.student = User.objects.create_user("stud", "stud@example.com", PW)
        self.verified = Establishment.objects.create(
            name="Canteen A", location="Building 1", created_by=self.admin,
            verification_status=Establishment.STATUS_VERIFIED)
        self.pending = Establishment.objects.create(name="Stall B", location="Gate 2", created_by=self.admin)

    def test_login_required(self):
        r = self.client.get(reverse("establishments:establishment_list"))
        self.assertEqual(r.status_code, 302)

    def test_student_sees_only_verified(self):
        self.client.login(username="stud", password=PW)
        r = self.client.get(reverse("establishments:establishment_list"))
        self.assertContains(r, "Canteen A")
        self.assertNotContains(r, "Stall B")
        r = self.client.get(reverse("establishments:establishment_detail", args=[self.pending.pk]))
        self.assertEqual(r.status_code, 404)

    def test_student_cannot_manage(self):
        self.client.login(username="stud", password=PW)
        for name, args in (("establishment_create", []), ("establishment_update", [self.verified.pk]),
                           ("establishment_delete", [self.verified.pk]), ("category_list", [])):
            self.assertEqual(self.client.get(reverse(f"establishments:{name}", args=args)).status_code, 403)
        r = self.client.post(reverse("establishments:establishment_verify", args=[self.pending.pk]))
        self.assertEqual(r.status_code, 403)

    def test_admin_crud_and_verify(self):
        self.client.login(username="boss", password=PW)
        r = self.client.post(reverse("establishments:establishment_create"),
                             {"name": "New Place", "location": "Gate 3", "contact_number": "0917 123 4567", "is_active": "on"})
        self.assertEqual(r.status_code, 302)
        e = Establishment.objects.get(name="New Place")
        self.assertEqual(e.created_by, self.admin)
        self.client.post(reverse("establishments:establishment_verify", args=[e.pk]))
        e.refresh_from_db()
        self.assertTrue(e.is_verified)
        self.client.post(reverse("establishments:establishment_delete", args=[e.pk]))
        self.assertFalse(Establishment.objects.filter(pk=e.pk).exists())

    def test_invalid_input_is_rejected(self):
        self.client.login(username="boss", password=PW)
        r = self.client.post(reverse("establishments:establishment_create"), {"name": "", "location": ""})
        self.assertContains(r, "This field is required")
        r = self.client.post(reverse("establishments:establishment_create"), {"name": "canteen a", "location": "building 1"})
        self.assertContains(r, "already exists")
        r = self.client.post(reverse("establishments:establishment_create"),
                             {"name": "X", "location": "Y", "contact_number": "abc"})
        self.assertContains(r, "valid contact number")

    def test_category_unique(self):
        self.client.login(username="boss", password=PW)
        Category.objects.create(name="Meals")
        r = self.client.post(reverse("establishments:category_create"), {"name": "meals"})
        self.assertContains(r, "already exists")