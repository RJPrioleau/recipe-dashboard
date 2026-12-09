from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("meals/new/", views.meal_save, name="meal_create"),
    path("meals/<int:pk>/", views.meal_detail, name="meal_detail"),
    path("meals/<int:pk>/edit/", views.meal_save, name="meal_edit"),
    path("meals/<int:pk>/cook/", views.start_cooking, name="cook_meal"),
    path("meals/<int:pk>/cook/<int:variant_pk>/", views.cook_meal, name="cook_meal_recipe"),
    path("meals/<int:pk>/cook/finish/", views.finish_cooking, name="finish_cooking"),
    path("meals/<int:pk>/history/<int:entry_pk>/", views.cooking_record, name="cooking_record"),
    path(
        "cooking-history/mark-as-cooked/",
        views.mark_as_cooked,
        name="mark_as_cooked",
    ),
]
