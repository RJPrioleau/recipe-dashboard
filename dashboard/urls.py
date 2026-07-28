from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path(
        "cooking-history/mark-as-cooked/",
        views.mark_as_cooked,
        name="mark_as_cooked",
    ),
]
