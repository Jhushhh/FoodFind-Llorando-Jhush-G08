from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.db import transaction

from accounts.decorators import role_required
from accounts.models import Profile

from .forms import CategoryForm, EstablishmentForm
from .models import Category, Establishment

admin_only = role_required(Profile.ROLE_ADMIN)


def _is_admin(user):
    return user.profile.role == Profile.ROLE_ADMIN


def _visible_establishments(user):
    """Students only see verified, active establishments. Admins see everything."""
    qs = Establishment.objects.select_related("created_by")
    if not _is_admin(user):
        qs = qs.filter(is_active=True, verification_status=Establishment.STATUS_VERIFIED)
    return qs


# ---------- Establishments: Read (any logged-in user) ----------
@login_required
def establishment_list(request):
    q = request.GET.get("q", "").strip()
    establishments = _visible_establishments(request.user)
    if q:
        establishments = establishments.filter(Q(name__icontains=q) | Q(location__icontains=q))
    return render(request, "establishments/establishment_list.html", {
        "establishments": establishments, "q": q, "is_admin": _is_admin(request.user),
    })


@login_required
def establishment_detail(request, pk):
    establishment = get_object_or_404(_visible_establishments(request.user), pk=pk)
    return render(request, "establishments/establishment_detail.html", {
        "establishment": establishment, "is_admin": _is_admin(request.user),
    })


# ---------- Establishments: Create / Update / Delete / Verify (admin only) ----------
@admin_only
def establishment_create(request):
    form = EstablishmentForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            establishment = form.save(commit=False)
            establishment.created_by = request.user
            establishment.save()
            messages.success(request, f'"{establishment.name}" was added. Verify it so students can see it.')
            return redirect("establishments:establishment_list")
        messages.error(request, "Please fix the errors below.")
    return render(request, "establishments/establishment_form.html", {"form": form, "title": "Add Establishment"})


@admin_only
def establishment_update(request, pk):
    establishment = get_object_or_404(Establishment, pk=pk)
    form = EstablishmentForm(request.POST or None, instance=establishment)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, f'"{establishment.name}" was updated.')
            return redirect("establishments:establishment_detail", pk=pk)
        messages.error(request, "Please fix the errors below.")
    return render(request, "establishments/establishment_form.html", {"form": form, "title": "Edit Establishment"})


@admin_only
def establishment_delete(request, pk):
    establishment = get_object_or_404(Establishment, pk=pk)
    if request.method == "POST":
        try:
            establishment.delete()
        except ProtectedError:
            messages.error(request, "This establishment is still used by other records. Mark it inactive instead.")
            return redirect("establishments:establishment_detail", pk=pk)
        messages.success(request, f'"{establishment.name}" was deleted.')
        return redirect("establishments:establishment_list")
    return render(request, "confirm_delete.html", {
        "object_label": f"establishment {establishment.name}",
        "cancel_url": "establishments:establishment_detail", "cancel_pk": pk,
    })


@admin_only
@require_POST
def establishment_verify(request, pk):
    establishment = get_object_or_404(Establishment, pk=pk)
    with transaction.atomic():
        establishment.verification_status = Establishment.STATUS_VERIFIED
        establishment.verified_by = request.user
        establishment.verified_at = timezone.now()
        establishment.save()
    messages.success(request, f'"{establishment.name}" is now verified and visible to students.')
    return redirect("establishments:establishment_detail", pk=pk)


# ---------- Categories (admin only) ----------
@admin_only
def category_list(request):
    return render(request, "establishments/category_list.html", {"categories": Category.objects.all()})


@admin_only
def category_create(request):
    form = CategoryForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Category added.")
            return redirect("establishments:category_list")
        messages.error(request, "Please fix the errors below.")
    return render(request, "establishments/category_form.html", {"form": form, "title": "Add Category"})


@admin_only
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    form = CategoryForm(request.POST or None, instance=category)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Category updated.")
            return redirect("establishments:category_list")
        messages.error(request, "Please fix the errors below.")
    return render(request, "establishments/category_form.html", {"form": form, "title": "Edit Category"})


@admin_only
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        try:
            category.delete()
        except ProtectedError:
            messages.error(request, "This category is used by food items, so it cannot be deleted.")
            return redirect("establishments:category_list")
        messages.success(request, "Category deleted.")
        return redirect("establishments:category_list")
    return render(request, "confirm_delete.html", {
        "object_label": f"category {category.name}", "cancel_url": "establishments:category_list",
    })