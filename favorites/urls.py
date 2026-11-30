from django.urls import path

from . import views

app_name = "favorites"

urlpatterns = [
    path("", views.favorite_list, name="favorite_list"),
    path("add/food/<int:pk>/", views.add_food, name="add_food"),
    path("add/establishment/<int:pk>/", views.add_establishment, name="add_establishment"),
    path("<int:pk>/remove/", views.remove_favorite, name="remove_favorite"),
]