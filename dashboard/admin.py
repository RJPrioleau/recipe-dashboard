from django.contrib import admin

from .models import CookingHistoryEntry, Meal


@admin.register(Meal)
class MealAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active", "updated_at"]
    list_filter = ["is_active"]
    ordering = ["name"]
    search_fields = ["name"]


@admin.register(CookingHistoryEntry)
class CookingHistoryEntryAdmin(admin.ModelAdmin):
    autocomplete_fields = ["meal"]
    date_hierarchy = "cooked_on"
    list_display = ["meal", "cooked_on", "created_at"]
    list_filter = ["cooked_on"]
    ordering = ["-cooked_on", "-created_at"]
    search_fields = ["meal__name"]