from decimal import Decimal

from django import forms

from establishments.models import Category, Establishment

from .models import FoodItem


class FoodItemForm(forms.ModelForm):
    class Meta:
        model = FoodItem
        fields = ("establishment", "category", "name", "description", "price", "is_available")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["establishment"].queryset = Establishment.objects.filter(is_active=True)

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price <= 0:
            raise forms.ValidationError("Price must be greater than 0.")
        return price

    def clean(self):
        cleaned = super().clean()
        establishment, name = cleaned.get("establishment"), (cleaned.get("name") or "").strip()
        if establishment and name:
            qs = FoodItem.objects.filter(establishment=establishment, name__iexact=name)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError("This establishment already sells an item with that name.")
            cleaned["name"] = name
        return cleaned


class FoodSearchForm(forms.Form):
    q = forms.CharField(label="Keyword", required=False, max_length=100)
    category = forms.ModelChoiceField(queryset=Category.objects.all(), required=False, empty_label="All categories")
    max_price = forms.DecimalField(label="Max price (PHP)", required=False, min_value=Decimal("1"),
                                   max_digits=8, decimal_places=2)


class BudgetForm(forms.Form):
    budget = forms.DecimalField(label="My budget for one meal (PHP)", min_value=Decimal("1"),
                                max_digits=8, decimal_places=2)