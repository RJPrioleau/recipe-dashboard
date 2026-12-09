from django.urls import path

from . import views

app_name = "recipes"
urlpatterns = [
    path("", views.recipe_list, name="list"),
    path("add/", views.entry_choice, name="add"),
    path("new/", views.recipe_create, name="create"),
    path("collections/", views.collection_list, name="collections"),
    path("collections/new/", views.collection_save, name="collection_create"),
    path("collections/<int:pk>/edit/", views.collection_save, name="collection_edit"),
    path("<int:pk>/", views.recipe_detail, name="detail"),
    path("variants/new/", views.variant_create, name="variant_create"),
    path("variants/<int:pk>/", views.variant_detail, name="variant"),
    path("variants/<int:pk>/half-batch/", views.variant_detail, {"half_batch": True}, name="half_batch"),
    path("variants/<int:pk>/edit/", views.preparation_edit, name="edit"),
    path("variants/<int:pk>/history/", views.revision_history, name="history"),
    path("revisions/<int:pk>/", views.revision_detail, name="revision"),
    path("revisions/<int:pk>/restore/", views.revision_restore, name="restore"),
]
