from datetime import date

from django.contrib import messages
from django.core import signing
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Exists, F, Max, OuterRef, Prefetch
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.formats import date_format
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from recipes.models import Revision

from .forms import CookingRecordRatingForm, MarkAsCookedForm, SavedMealForm
from .models import CookedPreparation, CookingHistoryEntry, Meal, MealComponent


COOKING_SNAPSHOT_SALT = "dashboard.cooking-snapshot"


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
            "entry_pk": last_history_entry.pk,
            "name": last_history_entry.meal_name_at_start or last_history_entry.meal.name,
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


def _components_with_current_revisions(meal):
    return meal.components.select_related("variant__recipe").prefetch_related(
        Prefetch("variant__revisions", queryset=Revision.objects.all()[:1], to_attr="current_revisions"),
    )


@require_GET
def meal_detail(request, pk):
    meal = get_object_or_404(Meal, pk=pk)
    components = _components_with_current_revisions(meal)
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
        "history_entries": meal.cooking_history_entries.all(),
    })


def _load_cooking_snapshot(token, meal, user):
    try:
        snapshot = signing.loads(token, salt=COOKING_SNAPSHOT_SALT)
    except signing.BadSignature as error:
        raise Http404("Open the meal and select Start Cooking first.") from error
    if snapshot["meal_id"] != meal.pk or snapshot["user_id"] != user.pk:
        raise Http404("This cooking run does not belong to this meal and account.")
    return snapshot


@require_GET
def start_cooking(request, pk):
    meal = get_object_or_404(Meal, pk=pk, is_active=True)
    components = list(_components_with_current_revisions(meal))
    if not components:
        raise Http404("This meal has no recipes.")
    if any(not component.variant.current_revisions for component in components):
        messages.error(request, "Save a preparation for every recipe before starting this meal.")
        return redirect("meal_detail", pk=meal.pk)

    preparations = [
        {
            "variant_id": component.variant_id,
            "revision_id": component.variant.current_revisions[0].pk,
            "recipe_name": component.variant.recipe.name,
            "variant_name": component.variant.name,
            "is_entree": component.is_entree,
        }
        for component in components
    ]
    token = signing.dumps({
        "meal_id": meal.pk,
        "meal_name": meal.name,
        "user_id": request.user.pk,
        "preparations": preparations,
    }, salt=COOKING_SNAPSHOT_SALT, compress=True)
    return redirect(reverse(
        "cook_meal_recipe", kwargs={"pk": meal.pk, "variant_pk": preparations[0]["variant_id"]},
        query={"cooking": token},
    ))


@require_GET
def cook_meal(request, pk, variant_pk):
    meal = get_object_or_404(Meal, pk=pk)
    token = request.GET.get("cooking", "")
    snapshot = _load_cooking_snapshot(token, meal, request.user)
    preparations = snapshot["preparations"]
    selected = next((item for item in preparations if item["variant_id"] == variant_pk), None)
    if selected is None:
        raise Http404("Recipe is not in this meal.")

    return render(request, "dashboard/cook_meal.html", {
        "meal": meal,
        "meal_name": snapshot["meal_name"],
        "preparations": preparations,
        "selected": selected,
        "revision": get_object_or_404(Revision, pk=selected["revision_id"]),
        "cooking_token": token,
    })


@require_POST
def finish_cooking(request, pk):
    meal = get_object_or_404(Meal, pk=pk)
    snapshot = _load_cooking_snapshot(request.POST.get("cooking", ""), meal, request.user)
    meal_name = snapshot["meal_name"]
    preparations = snapshot["preparations"]
    revision_ids = {item["revision_id"] for item in preparations}
    with transaction.atomic():
        if Revision.objects.filter(pk__in=revision_ids).count() != len(revision_ids):
            raise Http404("A preparation from this cooking run is no longer available.")
        entry, created = CookingHistoryEntry.objects.get_or_create(meal=meal, cooked_on=date.today())
        captured = CookingHistoryEntry.objects.filter(pk=entry.pk, meal_name_at_start="").update(
            meal_name_at_start=meal_name,
        )
        if captured:
            CookedPreparation.objects.bulk_create([
                CookedPreparation(
                    entry=entry, revision_id=item["revision_id"], recipe_name=item["recipe_name"],
                    variant_name=item["variant_name"], is_entree=item["is_entree"],
                )
                for item in preparations
            ])
    if created:
        messages.success(request, f"Finished cooking {meal_name}. Added to cooking history.")
    elif captured:
        messages.success(request, f"Saved the recipes used for {meal_name} to today’s cooking record.")
    else:
        messages.info(request, f"{meal_name} is already recorded as cooked today.")
    return redirect("home")


@require_http_methods(["GET", "POST"])
def cooking_record(request, pk, entry_pk):
    entry = get_object_or_404(
        CookingHistoryEntry.objects.select_related("meal"), pk=entry_pk, meal_id=pk,
    )
    form = CookingRecordRatingForm(request.POST if request.method == "POST" else None, instance=entry)
    if request.method == "POST" and form.is_valid():
        form.save(commit=False).save(update_fields=["rating"])
        messages.success(request, "Rating saved." if entry.rating is not None else "Rating cleared.")
        return redirect("cooking_record", pk=pk, entry_pk=entry_pk)

    return render(request, "dashboard/cooking_record.html", {
        "entry": entry,
        "meal_name": entry.meal_name_at_start or entry.meal.name,
        "preparations": entry.preparations.all(),
        "rating_form": form,
    }, status=400 if form.is_bound else 200)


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
