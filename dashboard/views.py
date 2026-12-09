from datetime import date

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Exists, F, Max, OuterRef, Prefetch
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.formats import date_format
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from recipes.models import Revision

from .forms import MarkAsCookedForm, SavedMealForm
from .models import CookingHistoryEntry, Meal, MealComponent


def _get_dashboard(suggestion_number):
    last_history_entry = CookingHistoryEntry.objects.select_related("meal").first()
    active_meals = Meal.objects.filter(is_active=True)
    meals_with_recipes = active_meals.filter(
        Exists(MealComponent.objects.filter(meal_id=OuterRef("pk"))),
    )
    prefer_meals_with_recipes = meals_with_recipes.exists()
    eligible_meals = meals_with_recipes if prefer_meals_with_recipes else active_meals
    ranked_meals = eligible_meals.annotate(
        last_cooked_on=Max("cooking_history_entries__cooked_on"),
    ).order_by(F("last_cooked_on").asc(nulls_first=True), "name", "pk")
    suggestion_page = Paginator(ranked_meals, 1).get_page(suggestion_number)
    suggested_meal = next(iter(suggestion_page), None)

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
        recipe_scope = " with recipes attached" if prefer_meals_with_recipes else ""
        if suggested_last_cooked_on is None:
            reason = f"This active meal{recipe_scope} has not been cooked yet."
        elif suggestion_page.number == 1:
            reason = f"This active meal{recipe_scope} was cooked least recently."
        else:
            reason = f"This is the next option in recency order for active meals{recipe_scope}."

        dashboard["suggested_meal"] = {
            "pk": suggested_meal.pk,
            "name": suggested_meal.name,
            "last_cooked_on": suggested_last_cooked_on,
            "reason": reason,
        }

    return dashboard, suggested_meal, suggestion_page


def _render_home(request, mark_as_cooked_form=None, status=200):
    dashboard, suggested_meal, suggestion_page = _get_dashboard(request.GET.get("suggestion", 1))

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
            "suggestion_page": suggestion_page,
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
    components = meal.components.select_related("variant__recipe").prefetch_related(
        Prefetch("variant__revisions", queryset=Revision.objects.all()[:1], to_attr="current_revisions"),
    )
    ingredient_groups = []
    for component in components:
        revisions = component.variant.current_revisions
        revision = revisions[0] if revisions else None
        lines = revision.ingredients.splitlines() if revision else []
        ingredient_groups.append({
            "variant": component.variant,
            "items": [
                {"key": f"{revision.pk}-{line_number}", "text": line.strip()}
                for line_number, line in enumerate(lines, start=1) if line.strip()
            ],
        })

    return render(request, "dashboard/meal_detail.html", {
        "meal": meal,
        "components": components,
        "ingredient_groups": ingredient_groups,
    })


def _get_cookable_meal(pk):
    return get_object_or_404(
        Meal.objects.filter(is_active=True).filter(
            Exists(MealComponent.objects.filter(meal_id=OuterRef("pk"))),
        ),
        pk=pk,
    )


@require_GET
def cook_meal(request, pk, variant_pk=None):
    meal = _get_cookable_meal(pk)
    components = list(meal.components.select_related("variant__recipe"))
    if variant_pk is None:
        selected = next(iter(components), None)
    else:
        selected = next((item for item in components if item.variant_id == variant_pk), None)
    if selected is None:
        raise Http404("Recipe is not in this meal.")

    return render(request, "dashboard/cook_meal.html", {
        "meal": meal,
        "components": components,
        "selected": selected,
        "revision": selected.variant.revisions.first(),
    })


@require_POST
def finish_cooking(request, pk):
    meal = _get_cookable_meal(pk)
    _, created = CookingHistoryEntry.objects.get_or_create(meal=meal, cooked_on=date.today())
    if created:
        messages.success(request, f"Finished cooking {meal.name}. Added to cooking history.")
    else:
        messages.info(request, f"{meal.name} is already recorded as cooked today.")
    return redirect("home")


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
