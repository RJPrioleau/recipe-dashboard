from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("meals/new/", views.meal_create, name="meal_create"),
    path("meals/<int:pk>/", views.meal_detail, name="meal_detail"),
    path(
        "cooking-history/mark-as-cooked/",
        views.mark_as_cooked,
        name="mark_as_cooked",
    ),
]
