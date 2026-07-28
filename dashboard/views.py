from datetime import date

from django.contrib import messages
from django.db.models import F, Max
from django.shortcuts import redirect, render
from django.utils.formats import date_format
from django.views.decorators.http import require_POST

from .forms import MarkAsCookedForm
from .models import CookingHistoryEntry, Meal


def _get_dashboard():
    last_history_entry = CookingHistoryEntry.objects.select_related("meal").first()
    suggested_meal = (
        Meal.objects.filter(is_active=True)
        .annotate(last_cooked_on=Max("cooking_history_entries__cooked_on"))
        .order_by(F("last_cooked_on").asc(nulls_first=True), "name")
        .first()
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

    return dashboard, suggested_meal


def _render_home(request, mark_as_cooked_form=None, status=200):
    dashboard, suggested_meal = _get_dashboard()

    if mark_as_cooked_form is None:
        mark_as_cooked_form = MarkAsCookedForm(
            initial={"meal": suggested_meal},
        )

    return render(
        request,
        "dashboard/home.html",
        {
            "dashboard": dashboard,
            "mark_as_cooked_form": mark_as_cooked_form,
        },
        status=status,
    )


def home(request):
    return _render_home(request)


@require_POST
def mark_as_cooked(request):
    form = MarkAsCookedForm(request.POST)

    if not form.is_valid():
        return _render_home(request, mark_as_cooked_form=form, status=400)

    history_entry = form.save()
    formatted_date = date_format(history_entry.cooked_on, "F j, Y")
    messages.success(
        request,
        f"{history_entry.meal.name} was marked as cooked on {formatted_date}.",
    )

    return redirect("home")
