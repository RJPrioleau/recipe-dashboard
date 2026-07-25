from django.shortcuts import render

from .models import CookingHistoryEntry, Meal


def home(request):
    last_history_entry = CookingHistoryEntry.objects.select_related("meal").first()
    suggested_meal = Meal.objects.filter(is_active=True).order_by("name").first()

    dashboard = {
        "last_cooked_meal": None,
        "suggested_meal": None,
    }

    if last_history_entry:
        dashboard["last_cooked_meal"] = {
            "name": last_history_entry.meal.name,
            "cooked_on": last_history_entry.cooked_on,
        }

    if suggested_meal:
        last_suggested_history_entry = (
            CookingHistoryEntry.objects.filter(meal=suggested_meal)
            .order_by("-cooked_on", "-created_at")
            .first()
        )

        dashboard["suggested_meal"] = {
            "name": suggested_meal.name,
            "last_cooked_on": (
                last_suggested_history_entry.cooked_on
                if last_suggested_history_entry
                else None
            ),
            "reason": "This is the first active saved meal alphabetically.",
        }

    return render(request, "dashboard/home.html", {"dashboard": dashboard})