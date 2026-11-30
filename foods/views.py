from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from accounts.models import Profile
from establishments.models import Establishment

from .forms import BudgetForm, FoodItemForm, FoodSearchForm
from .models import FoodItem, SearchHistory

admin_only = role_required(Profile.ROLE_ADMIN)
student_only = role_required(Profile.ROLE_STUDENT)


def _is_admin(user):
    return user.profile.role == Profile.ROLE_ADMIN


def visible_foods():
    """Foods students may see: available, from active and verified establishments."""
    return FoodItem.objects.filter(
        is_available=True, establishment__is_active=True,
        establishment__verification_status=Establishment.STATUS_VERIFIED,
    ).select_related("establishment", "category")


# ---------- Browse, search, filter ----------
@login_required
def food_list(request):
    form = FoodSearchForm(request.GET or None)
    foods = visible_foods()
    if form.is_bound and form.is_valid():
        q, category, max_price = form.cleaned_data["q"], form.cleaned_data["category"], form.cleaned_data["max_price"]
        if q:
            foods = foods.filter(Q(name__icontains=q) | Q(establishment__name__icontains=q))
        if category:
            foods = foods.filter(category=category)
        if max_price:
            foods = foods.filter(price__lte=max_price)
        if (q or category or max_price) and "page" not in request.GET and not _is_admin(request.user):
            SearchHistory.objects.create(user=request.user, keyword=q, category=category, max_budget=max_price)
    elif form.is_bound:
        messages.error(request, "Please fix the search filters.")
        foods = foods.none()
    page = Paginator(foods.order_by("price", "name"), 10).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "foods/food_list.html", {
        "form": form, "page": page, "params": params.urlencode(), "is_admin": _is_admin(request.user)})


@login_required
def food_detail(request, pk):
    qs = FoodItem.objects.select_related("establishment", "category", "created_by")
    food = get_object_or_404(qs if _is_admin(request.user) else visible_foods(), pk=pk)
    return render(request, "foods/food_detail.html", {"food": food, "is_admin": _is_admin(request.user)})


# ---------- Budget guide ----------
@login_required
def budget_guide(request):
    form = BudgetForm(request.GET or None)
    foods = None
    if form.is_bound:
        if form.is_valid():
            budget = form.cleaned_data["budget"]
            foods = visible_foods().filter(price__lte=budget).order_by("-price", "name")
            if not _is_admin(request.user):
                SearchHistory.objects.create(user=request.user, max_budget=budget)
        else:
            messages.error(request, "Enter a budget of at least PHP 1.")
       return render(request, "foods/budget_guide.html", {"form": form, "foods": foods, "is_admin": _is_admin(request.user)})


# ---------- Food items CRUD (admin only) ----------
@admin_only
def food_manage(request):
    foods = FoodItem.objects.select_related("establishment", "category")
    establishment_id = request.GET.get("establishment")
    if establishment_id and establishment_id.isdigit():
        foods = foods.filter(establishment_id=establishment_id)
    return render(request, "foods/food_manage.html", {
        "foods": foods, "establishments": Establishment.objects.all(), "selected": establishment_id})


@admin_only
def food_create(request):
    form = FoodItemForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            food = form.save(commit=False)
            food.created_by = request.user
            food.save()
            messages.success(request, f'"{food.name}" was added.')
            return redirect("foods:food_manage")
        messages.error(request, "Please fix the errors below.")
    return render(request, "foods/food_form.html", {"form": form, "title": "Add Food Item"})


@admin_only
def food_update(request, pk):
    food = get_object_or_404(FoodItem, pk=pk)
    form = FoodItemForm(request.POST or None, instance=food)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, f'"{food.name}" was updated.')
            return redirect("foods:food_manage")
        messages.error(request, "Please fix the errors below.")
    return render(request, "foods/food_form.html", {"form": form, "title": "Edit Food Item"})


@admin_only
def food_delete(request, pk):
    food = get_object_or_404(FoodItem, pk=pk)
    if request.method == "POST":
        try:
            food.delete()
        except ProtectedError:
            messages.error(request, "This item is saved in students' favorites. Mark it unavailable instead.")
            return redirect("foods:food_manage")
        messages.success(request, "Food item deleted.")
        return redirect("foods:food_manage")
    return render(request, "confirm_delete.html", {"object_label": f"food item {food.name}", "cancel_url": "foods:food_manage"})


# ---------- My search history (student, own records only) ----------
@student_only
def history_list(request):
    return render(request, "foods/history.html", {
        "searches": SearchHistory.objects.filter(user=request.user).select_related("category")})


@student_only
@require_POST
def history_delete(request, pk):
    search = get_object_or_404(SearchHistory, pk=pk, user=request.user)  # own records only
    search.delete()
    messages.success(request, "Search removed from your history.")
    return redirect("foods:history_list")


@student_only
@require_POST
def history_clear(request):
    count, _ = SearchHistory.objects.filter(user=request.user).delete()
    messages.success(request, f"Cleared {count} search(es).")
    return redirect("foods:history_list")