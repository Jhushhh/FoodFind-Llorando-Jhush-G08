from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from establishments.models import Category, Establishment

from .models import FoodItem, SearchHistory

PW = "StrongPass123!"


class FoodTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("boss", "boss@example.com", PW)
        self.student = User.objects.create_user("stud", "stud@example.com", PW)
        self.other = User.objects.create_user("other", "other@example.com", PW)
        self.est = Establishment.objects.create(
            name="Canteen A",
            location="B1",
            created_by=self.admin,
            verification_status=Establishment.STATUS_VERIFIED,
        )
        self.pending = Establishment.objects.create(name="Stall B", location="G2", created_by=self.admin)
        self.meals = Category.objects.create(name="Meals")
        self.drinks = Category.objects.create(name="Drinks")
        mk = lambda e, c, n, p: FoodItem.objects.create(
            establishment=e,
            category=c,
            name=n,
            price=Decimal(p),
            created_by=self.admin,
        )
        self.sisig = mk(self.est, self.meals, "Sisig", "70")
        self.juice = mk(self.est, self.drinks, "Juice", "25")
        self.hidden = mk(self.pending, self.meals, "Hidden Meal", "40")

    def test_login_required(self):
        for name in ("food_list", "budget_guide"):
            self.assertEqual(self.client.get(reverse(f"foods:{name}")).status_code, 302)

    def test_student_browse_hides_unverified(self):
        self.client.login(username="stud", password=PW)
        r = self.client.get(reverse("foods:food_list"))
        self.assertContains(r, "Sisig")
        self.assertNotContains(r, "Hidden Meal")
        self.assertEqual(self.client.get(reverse("foods:food_detail", args=[self.hidden.pk])).status_code, 404)

    def test_search_filter_records_history(self):
        self.client.login(username="stud", password=PW)
        r = self.client.get(reverse("foods:food_list"), {"q": "sis", "category": self.meals.pk, "max_price": "100"})
        self.assertContains(r, "Sisig")
        self.assertNotContains(r, "Juice")
        s = SearchHistory.objects.get(user=self.student)
        self.assertEqual((s.keyword, s.category, s.max_budget), ("sis", self.meals, Decimal("100")))

    def test_filter_validation(self):
        self.client.login(username="stud", password=PW)
        r = self.client.get(reverse("foods:food_list"), {"max_price": "0"})
        self.assertContains(r, "Ensure this value is greater than or equal to 1")
        self.assertEqual(SearchHistory.objects.count(), 0)

    def test_budget_guide(self):
        self.client.login(username="stud", password=PW)
        r = self.client.get(reverse("foods:budget_guide"), {"budget": "50"})
        self.assertContains(r, "Juice")
        self.assertNotContains(r, "Sisig")
        r = self.client.get(reverse("foods:budget_guide"), {"budget": "abc"})
        self.assertContains(r, "Enter a number")

    def test_student_cannot_manage_food(self):
        self.client.login(username="stud", password=PW)
        self.assertEqual(self.client.get(reverse("foods:food_manage")).status_code, 403)
        self.assertEqual(self.client.post(reverse("foods:food_delete", args=[self.sisig.pk])).status_code, 403)
        self.assertTrue(FoodItem.objects.filter(pk=self.sisig.pk).exists())

    def test_admin_crud(self):
        self.client.login(username="boss", password=PW)
        data = {
            "establishment": self.est.pk,
            "category": self.drinks.pk,
            "name": "Iced Tea",
            "price": "30",
            "is_available": "on",
        }
        self.assertEqual(self.client.post(reverse("foods:food_create"), data).status_code, 302)
        f = FoodItem.objects.get(name="Iced Tea")
        self.assertEqual(f.created_by, self.admin)
        data["price"] = "35"
        self.client.post(reverse("foods:food_update", args=[f.pk]), data)
        f.refresh_from_db()
        self.assertEqual(f.price, Decimal("35"))
        self.client.post(reverse("foods:food_delete", args=[f.pk]))
        self.assertFalse(FoodItem.objects.filter(pk=f.pk).exists())

    def test_admin_validation(self):
        self.client.login(username="boss", password=PW)
        base = {"establishment": self.est.pk, "category": self.drinks.pk, "name": "X", "price": "30"}
        self.assertContains(self.client.post(reverse("foods:food_create"), dict(base, price="0")), "greater than")
        self.assertContains(self.client.post(reverse("foods:food_create"), dict(base, price="-5")), "greater than")
        self.assertContains(self.client.post(reverse("foods:food_create"), dict(base, name="sisig")), "already sells")
        self.assertContains(self.client.post(reverse("foods:food_create"), dict(base, name="")), "required")

    def test_history_own_records_only(self):
        mine = SearchHistory.objects.create(user=self.student, keyword="a")
        theirs = SearchHistory.objects.create(user=self.other, keyword="b")
        self.client.login(username="stud", password=PW)
        self.assertEqual(self.client.post(reverse("foods:history_delete", args=[theirs.pk])).status_code, 404)
        self.assertTrue(SearchHistory.objects.filter(pk=theirs.pk).exists())
        self.client.post(reverse("foods:history_delete", args=[mine.pk]))
        self.assertFalse(SearchHistory.objects.filter(pk=mine.pk).exists())

    def test_admin_cannot_open_student_history(self):
        self.client.login(username="boss", password=PW)
        self.assertEqual(self.client.get(reverse("foods:history_list")).status_code, 403)