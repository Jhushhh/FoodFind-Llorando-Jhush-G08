from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=150, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Establishment(models.Model):
    STATUS_PENDING = "PENDING"
    STATUS_VERIFIED = "VERIFIED"
    STATUS_CHOICES = [(STATUS_PENDING, "Pending"), (STATUS_VERIFIED, "Verified")]

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="establishments"
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="verified_establishments",
    )
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=150)
    contact_number = models.CharField(max_length=20, blank=True)
    description = models.CharField(max_length=255, blank=True)
    verification_status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    verified_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["name", "location"], name="unique_establishment_name_location"),
        ]

    def __str__(self):
        return f"{self.name} ({self.location})"

    @property
    def is_verified(self):
        return self.verification_status == self.STATUS_VERIFIED