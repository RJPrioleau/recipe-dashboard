from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db.models.deletion import ProtectedError
from django.test import Client, SimpleTestCase, TestCase
from django.urls import reverse

from .models import Collection, Recipe, Revision, Variant
from .scaling import half_batch_ingredients


class HalfBatchIngredientTests(SimpleTestCase):
    def test_halves_clear_measurements_and_preserves_other_lines(self):
        original = (
            "2 cups milk\r\n½ tsp pepper\r\n1 1/2 tbsp oil\r\n"
            "• 2½ cups stock\r\n.5 tsp paprika\r\n200g flour\r\n\r\n"
            "salt to taste\r\n2 eggs\r\n1-2 cups water\r\n"
            "2 cups plus 1 tbsp flour\r\n1 tsp salt to taste\r\n1/0 cup sugar"
        )
        expected = (
            "1 cup milk\r\n1/4 tsp pepper\r\n3/4 tbsp oil\r\n"
            "• 1 1/4 cups stock\r\n1/4 tsp paprika\r\n100g flour\r\n\r\n"
            "salt to taste\r\n2 eggs\r\n1-2 cups water\r\n"
            "2 cups plus 1 tbsp flour\r\n1 tsp salt to taste\r\n1/0 cup sugar"
        )
        self.assertEqual(half_batch_ingredients(original), expected)


class RecipeLibraryTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="operator")
        self.client.force_login(self.user)
        self.collection = Collection.objects.create(name="Sauces")
        self.data = {
            "recipe_name": "Homemade Ranch",
            "collection": self.collection.pk,
            "variant_name": "Wing Ranch",
            "yield_text": "",
            "ingredients": "1 cup mayonnaise\n1/2 cup sour cream\n2 tbsp buttermilk\n"
                           "1 tsp Worcestershire sauce\n1 tsp apple cider vinegar\n"
                           "1 tsp dried dill weed\n1 tsp dried parsley\n"
                           "1/2 tsp garlic powder\n1/2 tsp onion powder\n"
                           "1/2 tsp black pepper\n1/4 tsp salt\n1/2 tsp sugar",
            "instructions": "Whisk everything together.\nRefrigerate for at least 1 hour.",
            "notes": "Keep thick for wing dipping.",
        }

    def create_recipe(self):
        self.client.post(reverse("recipes:create"), self.data)
        return Recipe.objects.get()

    def test_half_batch_preview_scales_current_variant_without_saving(self):
        recipe = self.create_recipe()
        variant = recipe.variants.get()
        Revision.objects.create(
            variant=variant, ingredients="2 cups milk\n½ tsp pepper\nsalt to taste",
            instructions="Stir and serve.", yield_text="4 servings",
        )
        before = list(Revision.objects.values())
        preview = reverse("recipes:half_batch", args=[variant.pk])
        self.assertContains(self.client.get(reverse("recipes:detail", args=[recipe.pk])), preview)
        response = self.client.get(preview)
        self.assertContains(response, "Half-batch preview")
        self.assertContains(response, "1 cup milk\n1/4 tsp pepper\nsalt to taste")
        self.assertContains(response, "Stir and serve.")
        self.assertContains(response, "Original yield / servings:")
        self.assertNotContains(response, "2 cups milk")
        self.assertEqual(self.client.post(preview).status_code, 405)
        self.assertEqual(list(Revision.objects.values()), before)

    def test_new_recipe_saves_all_ingredients_and_default_preparation_with_optional_yield(self):
        response = self.client.post(reverse("recipes:create"), self.data, follow=True)
        recipe = Recipe.objects.get()
        variant = recipe.variants.get()
        revision = variant.revisions.get()
        self.assertRedirects(response, reverse("recipes:detail", args=[recipe.pk]))
        self.assertEqual(recipe.collection, self.collection)
        self.assertTrue(variant.is_default)
        self.assertEqual(variant.name, "Wing Ranch")
        self.assertEqual(revision.yield_text, "")
        self.assertEqual(revision.ingredients, self.data["ingredients"])
        self.assertEqual(revision.instructions, self.data["instructions"])
        self.assertEqual(revision.notes, self.data["notes"])
        for ingredient in self.data["ingredients"].splitlines():
            self.assertContains(response, ingredient)
        self.assertContains(response, "Not specified")

    def test_invalid_recipe_does_not_create_partial_records_and_retains_input(self):
        for field in ["recipe_name", "collection", "variant_name", "ingredients", "instructions"]:
            with self.subTest(field=field):
                response = self.client.post(reverse("recipes:create"), {**self.data, field: ""})
                self.assertEqual(response.status_code, 400)
                self.assertIn(field, response.context["form"].errors)
                self.assertFalse(Recipe.objects.exists())
                self.assertFalse(Variant.objects.exists())
                self.assertFalse(Revision.objects.exists())
        self.assertContains(response, "1 cup mayonnaise", status_code=400)

    def test_failure_during_initial_revision_rolls_back_entire_recipe(self):
        with patch("recipes.models.Revision.save", side_effect=RuntimeError("save failed")):
            with self.assertRaises(RuntimeError):
                self.client.post(reverse("recipes:create"), self.data)
        self.assertFalse(Recipe.objects.exists())
        self.assertFalse(Variant.objects.exists())

    def test_half_batch_is_a_variant_without_requiring_scaling_math(self):
        recipe = self.create_recipe()
        response = self.client.post(reverse("recipes:variant_create"), {
            **self.data, "recipe": recipe.pk, "variant_name": "Half Batch",
            "ingredients": "A smaller amount of mayonnaise\nButtermilk as needed",
        }, follow=True)
        variant = recipe.variants.get(name="Half Batch")
        self.assertRedirects(response, reverse("recipes:variant", args=[variant.pk]))
        self.assertEqual(Recipe.objects.count(), 1)
        self.assertEqual(recipe.variants.count(), 2)
        self.assertFalse(variant.is_default)
        self.assertContains(response, "Sauces")
        self.assertContains(response, "Buttermilk as needed")
        self.assertEqual(recipe.variants.get(is_default=True).name, "Wing Ranch")

    def test_add_variant_preselects_parent_and_duplicate_name_is_rejected(self):
        recipe = self.create_recipe()
        response = self.client.get(reverse("recipes:variant_create"), {"recipe": recipe.pk})
        self.assertEqual(str(response.context["form"]["recipe"].value()), str(recipe.pk))
        response = self.client.post(reverse("recipes:variant_create"), {**self.data, "recipe": recipe.pk})
        self.assertEqual(response.status_code, 400)
        self.assertIn("variant_name", response.context["form"].errors)
        self.assertEqual(Variant.objects.count(), 1)
        self.assertEqual(Revision.objects.count(), 1)

    def test_missing_parent_is_rejected_without_saving(self):
        response = self.client.post(reverse("recipes:variant_create"), {**self.data, "recipe": 999})
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Variant.objects.exists())

    def test_edit_preserves_old_revision_and_shows_new_content(self):
        recipe = self.create_recipe()
        variant = recipe.variants.get()
        original = variant.revisions.get()
        response = self.client.post(reverse("recipes:edit", args=[variant.pk]), {
            **self.data, "previous_revision": original.pk, "ingredients": "Updated ingredient quantities",
        }, follow=True)
        self.assertContains(response, "Updated ingredient quantities")
        self.assertEqual(variant.revisions.count(), 2)
        original.refresh_from_db()
        self.assertEqual(original.ingredients, self.data["ingredients"])
        history = self.client.get(reverse("recipes:history", args=[variant.pk]))
        for revision in variant.revisions.all():
            self.assertContains(history, reverse("recipes:revision", args=[revision.pk]))
        old_page = self.client.get(reverse("recipes:revision", args=[original.pk]))
        self.assertContains(old_page, "1 cup mayonnaise")
        self.assertNotContains(old_page, "Updated ingredient quantities")
        self.assertNotContains(old_page, "Edit Preparation")

    def test_unchanged_or_stale_edit_does_not_add_a_revision(self):
        recipe = self.create_recipe()
        variant = recipe.variants.get()
        original = variant.revisions.get()
        url = reverse("recipes:edit", args=[variant.pk])
        unchanged = {**self.data, "previous_revision": original.pk}
        response = self.client.post(url, unchanged, follow=True)
        self.assertContains(response, "No changes to save.")
        self.assertEqual(variant.revisions.count(), 1)
        self.client.post(url, {**unchanged, "ingredients": "First edit"})
        response = self.client.post(url, {**unchanged, "ingredients": "Stale edit"})
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, "Stale edit", status_code=400)
        self.assertContains(response, "changed since you opened it", status_code=400)
        self.assertEqual(variant.revisions.count(), 2)
        self.assertEqual(variant.revisions.first().ingredients, "First edit")

    def test_invalid_edit_preserves_latest_revision(self):
        recipe = self.create_recipe()
        variant = recipe.variants.get()
        response = self.client.post(reverse("recipes:edit", args=[variant.pk]), {
            **self.data, "previous_revision": variant.revisions.get().pk, "ingredients": "",
        })
        self.assertEqual(response.status_code, 400)
        self.assertEqual(variant.revisions.count(), 1)

    def test_collection_creation_rename_and_browsing(self):
        recipe = self.create_recipe()
        response = self.client.post(reverse("recipes:collection_create"), {"name": "Drinks"})
        self.assertRedirects(response, reverse("recipes:collections"))
        drinks = Collection.objects.get(name="Drinks")
        self.client.post(reverse("recipes:collection_edit", args=[self.collection.pk]), {"name": "Dips"})
        recipe.refresh_from_db()
        self.assertEqual(recipe.collection.name, "Dips")
        response = self.client.get(reverse("recipes:list"), {"collection": self.collection.pk})
        self.assertContains(response, "Homemade Ranch")
        response = self.client.get(reverse("recipes:list"), {"collection": drinks.pk})
        self.assertNotContains(response, "Homemade Ranch")
        self.assertContains(response, "No recipes here yet")
        self.assertEqual(self.client.get(reverse("recipes:list"), {"collection": "invalid"}).status_code, 404)

    def test_duplicate_collection_is_rejected(self):
        response = self.client.post(reverse("recipes:collection_create"), {"name": "Sauces"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Collection.objects.count(), 1)

    def test_empty_entry_pages_explain_prerequisites(self):
        self.collection.delete()
        response = self.client.get(reverse("recipes:create"))
        self.assertContains(response, "Create a collection before entering your first recipe")
        response = self.client.get(reverse("recipes:variant_create"))
        self.assertContains(response, "Add a recipe before creating a variant")

    def test_get_requests_do_not_save_and_choice_page_links_both_paths(self):
        for name in ["list", "add", "create", "variant_create", "collections", "collection_create"]:
            self.assertEqual(self.client.get(reverse(f"recipes:{name}")).status_code, 200)
        self.assertFalse(Recipe.objects.exists())
        response = self.client.get(reverse("recipes:add"))
        self.assertContains(response, reverse("recipes:create"))
        self.assertContains(response, reverse("recipes:variant_create"))

    def test_history_is_read_only_and_recipe_text_is_escaped(self):
        self.client.post(reverse("recipes:create"), {**self.data, "notes": "<script>alert(1)</script>"})
        revision = Revision.objects.get()
        response = self.client.get(reverse("recipes:revision", args=[revision.pk]))
        self.assertNotContains(response, "<script>")
        self.assertContains(response, "&lt;script&gt;")
        self.assertEqual(self.client.post(reverse("recipes:revision", args=[revision.pk]), {}).status_code, 405)

    def test_forms_require_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post(reverse("recipes:create"), self.data).status_code, 403)
        self.assertFalse(Recipe.objects.exists())

    def test_recipe_hierarchy_protects_saved_content_from_parent_deletion(self):
        recipe = self.create_recipe()
        for parent in [self.collection, recipe, recipe.variants.get()]:
            with self.subTest(parent=parent), self.assertRaises(ProtectedError):
                parent.delete()

    def test_restore_copies_all_content_and_preserves_both_existing_revisions(self):
        recipe = self.create_recipe()
        variant = recipe.variants.get()
        original = variant.revisions.get()
        other = Variant.objects.create(recipe=recipe, name="Half Batch")
        other_revision = Revision.objects.create(
            variant=other, ingredients="Half batch ingredients", instructions="Mix",
        )
        updated = Revision.objects.create(
            variant=variant, yield_text="2 cups", ingredients="Updated ingredients",
            instructions="Updated instructions", notes="Updated notes",
        )
        response = self.client.get(reverse("recipes:revision", args=[original.pk]))
        self.assertContains(response, "Make This Revision Current")
        self.assertContains(response, f'action="{reverse("recipes:restore", args=[original.pk])}"')
        before = list(variant.revisions.values())
        response = self.client.post(reverse("recipes:restore", args=[original.pk]), follow=True)
        self.assertRedirects(response, reverse("recipes:variant", args=[variant.pk]))
        self.assertContains(response, "All earlier revisions are preserved.")
        self.assertContains(response, "1 cup mayonnaise")
        restored = variant.revisions.first()
        self.assertNotIn(restored.pk, [original.pk, updated.pk])
        self.assertEqual(variant.revisions.count(), 3)
        for field in ["yield_text", "ingredients", "instructions", "notes"]:
            self.assertEqual(getattr(restored, field), getattr(original, field))
        self.assertEqual(list(variant.revisions.exclude(pk=restored.pk).values()), before)
        self.assertEqual(other.revisions.get(), other_revision)

    def test_restore_requires_post_and_csrf_and_rejects_missing_revision(self):
        self.create_recipe()
        revision = Revision.objects.get()
        url = reverse("recipes:restore", args=[revision.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post(url).status_code, 403)
        self.assertEqual(self.client.post(reverse("recipes:restore", args=[999999])).status_code, 404)
        self.assertEqual(Revision.objects.count(), 1)

    def test_current_revision_does_not_offer_restore_or_create_duplicate(self):
        self.create_recipe()
        revision = Revision.objects.get()
        response = self.client.get(reverse("recipes:revision", args=[revision.pk]))
        self.assertNotContains(response, "Make This Revision Current")
        response = self.client.post(reverse("recipes:restore", args=[revision.pk]), follow=True)
        self.assertContains(response, "This revision is already current.")
        self.assertEqual(Revision.objects.count(), 1)
