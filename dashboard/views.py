from datetime import date

from django.db.models import F, Max
from django.shortcuts import render

from .forms import MarkAsCookedForm
from .models import CookingHistoryEntry, Meal


def home(request):
    last_history_entry = CookingHistoryEntry.objects.select_related("meal").first()
    suggested_meal = (
        Meal.objects.filter(is_active=True)
        .annotate(last_cooked_on=Max("cooking_history_entries__cooked_on"))
        .order_by(F("last_cooked_on").asc(nulls_first=True), "name")
        .first()
    )

    mark_as_cooked_form = MarkAsCookedForm(
        initial={"meal": suggested_meal},
    )

    dashboard: dict[str, dict[str, object] | None] = {
        "last_cooked_meal": None,
        "suggested_meal": None,
    }

    if last_history_entry:
        dashboard["last_cooked_meal"] = {
            "name": last_history_entry.meal.name,
            "cooked_on": last_history_entry.cooked_on,
        }

    if suggested_meal:
        suggested_last_cooked_on: date | None = getattr(
            suggested_meal,
            "last_cooked_on",
        )

        dashboard["suggested_meal"] = {
            "name": suggested_meal.name,
            "last_cooked_on": suggested_last_cooked_on,
            "reason": (
                "This active meal has not been cooked yet."
                if suggested_last_cooked_on is None
                else "This active meal was cooked least recently."
            ),
        }

    return render(
        request,
        "dashboard/home.html",
        {
            "dashboard": dashboard,
            "mark_as_cooked_form": mark_as_cooked_form,
        },
    )