from datetime import date

from django.contrib import messages
from django.db.models import Exists, F, Max, OuterRef
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.formats import date_format
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .forms import MarkAsCookedForm, SavedMealForm
from .models import CookingHistoryEntry, Meal, MealComponent


def _get_dashboard():
    last_history_entry = CookingHistoryEntry.objects.select_related("meal").first()
    suggested_meal = (
        Meal.objects.filter(is_active=True)
        .annotate(
            has_recipes=Exists(MealComponent.objects.filter(meal_id=OuterRef("pk"))),
            last_cooked_on=Max("cooking_history_entries__cooked_on"),
        )
        .order_by("-has_recipes", F("last_cooked_on").asc(nulls_first=True), "name")
        .first()
    )

    dashboard: dict[str, dict[str, object] | None] = {
        "last_cooked_meal": None,
        "suggested_meal": None,
    }

    if last_history_entry:
        dashboard["last_cooked_meal"] = {
            "pk": last_history_entry.meal_id,
            "name": last_history_entry.meal.name,
            "cooked_on": last_history_entry.cooked_on,
        }

    if suggested_meal:
        suggested_last_cooked_on: date | None = getattr(
            suggested_meal,
            "last_cooked_on",
        )
        recipe_scope = " with recipes attached" if suggested_meal.has_recipes else ""

        dashboard["suggested_meal"] = {
            "pk": suggested_meal.pk,
            "name": suggested_meal.name,
            "last_cooked_on": suggested_last_cooked_on,
            "reason": (
                f"This active meal{recipe_scope} has not been cooked yet."
                if suggested_last_cooked_on is None
                else f"This active meal{recipe_scope} was cooked least recently."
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
            "saved_meals": Meal.objects.all(),
        },
        status=status,
    )


def home(request):
    return _render_home(request)


@require_http_methods(["GET", "POST"])
def meal_save(request, pk=None):
    meal = get_object_or_404(Meal, pk=pk) if pk is not None else None
    form = SavedMealForm(request.POST if request.method == "POST" else None, instance=meal)
    if request.method == "POST" and form.is_valid():
        meal = form.save_meal()
        return redirect("meal_detail", pk=meal.pk)

    return render(request, "dashboard/meal_form.html", {
        "form": form,
        "meal": meal,
        "title": "Edit Meal" if meal else "Create a meal",
        "can_save_meal": form.is_bound or form.fields["entree"].queryset.count() >= 2,
    }, status=400 if form.is_bound else 200)


@require_GET
def meal_detail(request, pk):
    meal = get_object_or_404(Meal, pk=pk)
    return render(request, "dashboard/meal_detail.html", {
        "meal": meal,
        "components": meal.components.select_related("variant__recipe"),
    })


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
