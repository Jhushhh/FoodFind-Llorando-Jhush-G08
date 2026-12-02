from decimal import Decimal

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from establishments.models import Category, Establishment
from foods.models import FoodItem

from .models import Favorite

PW = "StrongPass123!"


class FavoriteTests(TestCase):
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
        self.food = FoodItem.objects.create(
            establishment=self.est,
            category=Category.objects.create(name="Meals"),
            name="Sisig",
            price=Decimal("70"),
            created_by=self.admin,
        )

    def test_login_required(self):
        self.assertEqual(self.client.get(reverse("favorites:favorite_list")).status_code, 302)

    def test_add_list_remove(self):
        self.client.login(username="stud", password=PW)
        self.client.post(reverse("favorites:add_food", args=[self.food.pk]))
        self.client.post(reverse("favorites:add_establishment", args=[self.est.pk]))
        self.assertEqual(Favorite.objects.filter(user=self.student).count(), 2)
        self.assertContains(self.client.get(reverse("favorites:favorite_list")), "Sisig")
        fav = Favorite.objects.get(user=self.student, food=self.food)
        self.client.post(reverse("favorites:remove_favorite", args=[fav.pk]))
        self.assertFalse(Favorite.objects.filter(pk=fav.pk).exists())

    def test_no_duplicates(self):
        self.client.login(username="stud", password=PW)
        for _ in range(2):
            self.client.post(reverse("favorites:add_food", args=[self.food.pk]))
        self.assertEqual(Favorite.objects.filter(user=self.student, food=self.food).count(), 1)

    def test_own_records_only(self):
        fav = Favorite.objects.create(user=self.other, food=self.food)
        self.client.login(username="stud", password=PW)
        self.assertEqual(self.client.post(reverse("favorites:remove_favorite", args=[fav.pk])).status_code, 404)
        self.assertNotContains(self.client.get(reverse("favorites:favorite_list")), "Sisig")
        self.assertTrue(Favorite.objects.filter(pk=fav.pk).exists())

    def test_admin_blocked(self):
        self.client.login(username="boss", password=PW)
        self.assertEqual(self.client.get(reverse("favorites:favorite_list")).status_code, 403)
        self.assertEqual(self.client.post(reverse("favorites:add_food", args=[self.food.pk])).status_code, 403)

    def test_exactly_one_target_constraint(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Favorite.objects.create(user=self.student)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Favorite.objects.create(user=self.student, food=self.food, establishment=self.est)

    def test_cannot_delete_saved_food(self):
        Favorite.objects.create(user=self.student, food=self.food)
        self.client.login(username="boss", password=PW)
        self.client.post(reverse("foods:food_delete", args=[self.food.pk]))
        self.assertTrue(FoodItem.objects.filter(pk=self.food.pk).exists())

    def test_missing_id_returns_404(self):
        self.client.login(username="stud", password=PW)
        self.assertEqual(self.client.post(reverse("favorites:add_food", args=[99999])).status_code, 404)