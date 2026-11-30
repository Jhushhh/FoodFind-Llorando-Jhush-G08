from django.urls import path

from . import views

app_name = "establishments"

urlpatterns = [
    path("establishments/", views.establishment_list, name="establishment_list"),
    path("establishments/add/", views.establishment_create, name="establishment_create"),
    path("establishments/<int:pk>/", views.establishment_detail, name="establishment_detail"),
    path("establishments/<int:pk>/edit/", views.establishment_update, name="establishment_update"),
    path("establishments/<int:pk>/delete/", views.establishment_delete, name="establishment_delete"),
    path("establishments/<int:pk>/verify/", views.establishment_verify, name="establishment_verify"),
    path("categories/", views.category_list, name="category_list"),
    path("categories/add/", views.category_create, name="category_create"),
    path("categories/<int:pk>/edit/", views.category_update, name="category_update"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),
]