import re

from django import forms

from .models import Category, Establishment


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "description")

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        qs = Category.objects.filter(name__iexact=name)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("A category with this name already exists.")
        return name


class EstablishmentForm(forms.ModelForm):
    class Meta:
        model = Establishment
        fields = ("name", "location", "contact_number", "description", "is_active")

    def validate_unique(self):
        """Duplicates are checked in clean() (case-insensitive) with one clear message."""
        pass

    def clean_contact_number(self):
        number = self.cleaned_data.get("contact_number", "").strip()
        if number and not re.fullmatch(r"[0-9+\-\s()]{7,20}", number):
            raise forms.ValidationError("Enter a valid contact number (7-20 digits, +, -, spaces).")
        return number

    def clean(self):
        cleaned = super().clean()
        name = (cleaned.get("name") or "").strip()
        location = (cleaned.get("location") or "").strip()
        if name and location:
            qs = Establishment.objects.filter(name__iexact=name, location__iexact=location)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError("This establishment already exists at that location.")
            cleaned["name"], cleaned["location"] = name, location
        return cleaned