from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .forms import CollectionForm, EditPreparationForm, NewRecipeForm, NewVariantForm
from .models import Collection, Recipe, Revision, Variant
from .scaling import half_batch_ingredients


def render_form(request, form, title, cancel_url, **context):
    return render(request, "recipes/form.html", {
        "form": form, "title": title, "cancel_url": cancel_url, **context,
    }, status=400 if form.is_bound and form.errors else 200)


@require_GET
def recipe_list(request):
    recipes = Recipe.objects.select_related("collection")
    selected = None
    if request.GET.get("collection"):
        try:
            collection_id = int(request.GET["collection"])
        except ValueError:
            collection_id = 0
        selected = get_object_or_404(Collection, pk=collection_id)
        recipes = recipes.filter(collection=selected)
    return render(request, "recipes/list.html", {
        "recipes": recipes, "collections": Collection.objects.all(),
        "selected_collection": selected,
    })


@require_GET
def entry_choice(request):
    return render(request, "recipes/entry_choice.html")


@require_http_methods(["GET", "POST"])
def recipe_create(request):
    form = NewRecipeForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        # A recipe, its default variant, and its first revision are one save.
        with transaction.atomic():
            recipe = Recipe.objects.create(
                name=form.cleaned_data["recipe_name"],
                collection=form.cleaned_data["collection"],
            )
            variant = Variant.objects.create(
                recipe=recipe, name=form.cleaned_data["variant_name"], is_default=True,
            )
            revision = form.save(commit=False)
            revision.variant = variant
            revision.save()
        messages.success(request, f"Saved {recipe.name} — {variant.name}.")
        return redirect("recipes:detail", pk=recipe.pk)
    return render_form(
        request, form, "New Recipe", reverse("recipes:list"),
        needs_collection=not Collection.objects.exists(),
    )


@require_http_methods(["GET", "POST"])
def variant_create(request):
    form = NewVariantForm(
        request.POST if request.method == "POST" else None,
        initial={"recipe": request.GET.get("recipe")},
    )
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            variant = Variant.objects.create(
                recipe=form.cleaned_data["recipe"], name=form.cleaned_data["variant_name"],
            )
            revision = form.save(commit=False)
            revision.variant = variant
            revision.save()
        messages.success(request, f"Added {variant.name} to {variant.recipe.name}.")
        return redirect("recipes:variant", pk=variant.pk)
    return render_form(
        request, form, "Add Variant", reverse("recipes:list"),
        needs_recipe=not Recipe.objects.exists(),
    )


@require_GET
def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe.objects.select_related("collection"), pk=pk)
    variants = list(recipe.variants.all())
    default = next((variant for variant in variants if variant.is_default), None)
    return render(request, "recipes/detail.html", {
        "recipe": recipe, "variants": variants, "variant": default,
        "revision": default.revisions.first() if default else None,
    })


@require_GET
def variant_detail(request, pk, half_batch=False):
    variant = get_object_or_404(Variant.objects.select_related("recipe__collection"), pk=pk)
    revision = variant.revisions.first()
    return render(request, "recipes/detail.html", {
        "recipe": variant.recipe, "variants": variant.recipe.variants.all(),
        "variant": variant, "revision": revision,
        "half_batch": half_batch,
        "preview_ingredients": half_batch_ingredients(revision.ingredients) if half_batch and revision else None,
    })


@require_http_methods(["GET", "POST"])
def preparation_edit(request, pk):
    variant = get_object_or_404(Variant.objects.select_related("recipe"), pk=pk)
    current = variant.revisions.first()
    fields = ["yield_text", "ingredients", "instructions", "notes"]
    initial = {field: getattr(current, field) for field in fields} if current else {}
    initial["previous_revision"] = current.pk if current else 0
    # No instance is passed: a valid edit inserts a new snapshot.
    form = EditPreparationForm(
        request.POST if request.method == "POST" else None, initial=initial,
    )
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            Variant.objects.select_for_update().get(pk=variant.pk)
            latest = variant.revisions.first()
            if form.cleaned_data["previous_revision"] != (latest.pk if latest else 0):
                form.add_error(None, "This preparation changed since you opened it. "
                               "Keep a copy of your edits, then reopen the latest preparation.")
            elif latest and all(form.cleaned_data[field] == getattr(latest, field) for field in fields):
                messages.info(request, "No changes to save.")
                return redirect("recipes:variant", pk=variant.pk)
            else:
                revision = form.save(commit=False)
                revision.variant = variant
                revision.save()
                messages.success(request, "Saved your update. The previous revision is still available.")
                return redirect("recipes:variant", pk=variant.pk)
    return render_form(request, form, f"Edit {variant.recipe.name} — {variant.name}",
                       reverse("recipes:variant", args=[variant.pk]))


@require_GET
def revision_history(request, pk):
    variant = get_object_or_404(Variant.objects.select_related("recipe"), pk=pk)
    return render(request, "recipes/history.html", {
        "variant": variant, "revisions": variant.revisions.all(),
    })


@require_GET
def revision_detail(request, pk):
    revision = get_object_or_404(
        Revision.objects.select_related("variant__recipe__collection"), pk=pk,
    )
    return render(request, "recipes/detail.html", {
        "recipe": revision.variant.recipe, "variant": revision.variant,
        "revision": revision, "historical": True,
        "can_restore": revision.variant.revisions.first().pk != revision.pk,
    })


@require_POST
def revision_restore(request, pk):
    source = get_object_or_404(
        Revision.objects.select_related("variant__recipe"), pk=pk,
    )
    with transaction.atomic():
        Variant.objects.select_for_update().get(pk=source.variant_id)
        latest = source.variant.revisions.first()
        if latest.pk == source.pk:
            messages.info(request, "This revision is already current.")
        else:
            # Restore by copying content, never by modifying a saved revision.
            Revision.objects.create(
                variant=source.variant,
                yield_text=source.yield_text,
                ingredients=source.ingredients,
                instructions=source.instructions,
                notes=source.notes,
            )
            messages.success(
                request,
                f"Restored revision {source.pk} for {source.variant.recipe.name} "
                f"— {source.variant.name} as a new current revision. All earlier revisions are preserved.",
            )
    return redirect("recipes:variant", pk=source.variant_id)


@require_GET
def collection_list(request):
    return render(request, "recipes/collections.html", {"collections": Collection.objects.all()})


@require_http_methods(["GET", "POST"])
def collection_save(request, pk=None):
    collection = get_object_or_404(Collection, pk=pk) if pk else None
    form = CollectionForm(request.POST if request.method == "POST" else None, instance=collection)
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        messages.success(request, f"Saved collection {saved.name}.")
        return redirect("recipes:collections")
    return render_form(request, form, "Rename Collection" if collection else "New Collection",
                       reverse("recipes:collections"))
