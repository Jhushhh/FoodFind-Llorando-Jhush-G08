from django.conf import settings
from django.db import models
from django.db.models import Q

from establishments.models import Establishment
from foods.models import FoodItem


class Favorite(models.Model):
    """A food item OR an establishment saved by a student. Exactly one target is filled."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favorites")
    food = models.ForeignKey(FoodItem, on_delete=models.PROTECT, null=True, blank=True, related_name="favorites")
    establishment = models.ForeignKey(Establishment, on_delete=models.PROTECT, null=True, blank=True,
                                      related_name="favorites")
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-saved_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "food"], condition=Q(food__isnull=False),
                                    name="unique_favorite_food_per_user"),
            models.UniqueConstraint(fields=["user", "establishment"], condition=Q(establishment__isnull=False),
                                    name="unique_favorite_establishment_per_user"),
            models.CheckConstraint(
                condition=(Q(food__isnull=False, establishment__isnull=True)
                           | Q(food__isnull=True, establishment__isnull=False)),
                name="favorite_exactly_one_target"),
        ]

    def __str__(self):
        return f"{self.user} -> {self.food or self.establishment}"

    @property
    def target_name(self):
        return self.food.name if self.food_id else self.establishment.name