from django.urls import path

from . import views

app_name = "foods"

urlpatterns = [
    path("", views.food_list, name="food_list"),
    path("budget/", views.budget_guide, name="budget_guide"),
    path("history/", views.history_list, name="history_list"),
    path("history/<int:pk>/delete/", views.history_delete, name="history_delete"),
    path("history/clear/", views.history_clear, name="history_clear"),
    path("manage/", views.food_manage, name="food_manage"),
    path("manage/add/", views.food_create, name="food_create"),
    path("manage/<int:pk>/edit/", views.food_update, name="food_update"),
    path("manage/<int:pk>/delete/", views.food_delete, name="food_delete"),
    path("<int:pk>/", views.food_detail, name="food_detail"),
]