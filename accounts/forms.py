import re

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile

MAX_PHOTO_BYTES = 2 * 1024 * 1024  # 2 MB
PHONE_RE = re.compile(r"[0-9+\-\s()]{7,20}")


def validate_contact_number(value):
    value = (value or "").strip()
    if value and not PHONE_RE.fullmatch(value):
        raise forms.ValidationError("Enter a valid contact number (7-20 digits, +, -, spaces).")
    return value


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    contact_number = forms.CharField(max_length=20, required=False)

    class Meta:
        model = User
        fields = ("first_name", "last_name", "username", "email", "contact_number", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_contact_number(self):
        return validate_contact_number(self.cleaned_data.get("contact_number"))

    def clean_first_name(self):
        return self.cleaned_data["first_name"].strip()

    def clean_last_name(self):
        return self.cleaned_data["last_name"].strip()

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
            # The signal already created the Profile (role = student).
            user.profile.contact_number = self.cleaned_data.get("contact_number", "")
            user.profile.save()
        return user


class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This email is already used by another account.")
        return email


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("contact_number", "photo")

    def clean_contact_number(self):
        return validate_contact_number(self.cleaned_data.get("contact_number"))

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if photo and hasattr(photo, "size"):
            if photo.size > MAX_PHOTO_BYTES:
                raise forms.ValidationError("Photo must be 2 MB or smaller.")
            if not photo.name.lower().endswith((".jpg", ".jpeg", ".png")):
                raise forms.ValidationError("Only JPG or PNG photos are allowed.")
        return photo