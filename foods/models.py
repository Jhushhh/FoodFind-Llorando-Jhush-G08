from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q

from establishments.models import Category, Establishment


class FoodItem(models.Model):
    establishment = models.ForeignKey(Establishment, on_delete=models.PROTECT, related_name="food_items")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="food_items")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="food_items")
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    is_available = models.BooleanField(default=True)
    date_added = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["establishment", "name"], name="unique_food_per_establishment"),
            models.CheckConstraint(condition=Q(price__gt=0), name="food_price_positive"),
        ]

    def __str__(self):
        return f"{self.name} - P{self.price}"


class SearchHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="searches")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="searches")
    keyword = models.CharField(max_length=100, blank=True)
    max_budget = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    searched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-searched_at"]
        verbose_name_plural = "search history"

    def __str__(self):
        return f"{self.user} searched at {self.searched_at:%Y-%m-%d %H:%M}"