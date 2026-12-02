from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from django.db import IntegrityError, transaction

from accounts.decorators import role_required
from accounts.models import Profile
from establishments.models import Establishment
from foods.views import visible_foods

from .models import Favorite

student_only = role_required(Profile.ROLE_STUDENT)


def _back(request, fallback="favorites:favorite_list"):
    next_url = request.META.get("HTTP_REFERER")
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect(fallback)


@student_only
def favorite_list(request):
    favorites = Favorite.objects.filter(user=request.user).select_related(
        "food__establishment", "food__category", "establishment")
    return render(request, "favorites/favorite_list.html", {"favorites": favorites})


@student_only
@require_POST
def add_food(request, pk):
    food = get_object_or_404(visible_foods(), pk=pk)
    try:
        with transaction.atomic():
            _, created = Favorite.objects.get_or_create(user=request.user, food=food)
    except IntegrityError:
        created = False
    messages.success(request, f'"{food.name}" saved to your favorites.' if created
                     else f'"{food.name}" is already in your favorites.')
    return _back(request)


@student_only
@require_POST
def add_establishment(request, pk):
    establishment = get_object_or_404(
        Establishment, pk=pk, is_active=True, verification_status=Establishment.STATUS_VERIFIED)
    _, created = Favorite.objects.get_or_create(user=request.user, establishment=establishment)
    messages.success(request, f'"{establishment.name}" saved to your favorites.' if created
                     else f'"{establishment.name}" is already in your favorites.')
    return _back(request)


@student_only
@require_POST
def remove_favorite(request, pk):
    favorite = get_object_or_404(Favorite, pk=pk, user=request.user)  # own records only
    name = favorite.target_name
    favorite.delete()
    messages.success(request, f'"{name}" removed from your favorites.')
    return redirect("favorites:favorite_list")