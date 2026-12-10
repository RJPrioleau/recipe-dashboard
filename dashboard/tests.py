from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from recipes.models import Collection, Recipe, Revision, Variant

from .forms import MarkAsCookedForm
from .models import CookedPreparation, CookingHistoryEntry, Meal


class SavedMealTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="operator")
        collection = Collection.objects.create(name="Dinner recipes")
        chicken = Recipe.objects.create(name="Roast Chicken", collection=collection)
        cls.entree = Variant.objects.create(recipe=chicken, name="Original", is_default=True)
        cls.other_variant = Variant.objects.create(recipe=chicken, name="Spicy")
        rice = Recipe.objects.create(name="Rice", collection=collection)
        cls.side = Variant.objects.create(recipe=rice, name="Original", is_default=True)
        salad = Recipe.objects.create(name="Salad", collection=collection)
        cls.salad = Variant.objects.create(recipe=salad, name="Original", is_default=True)

    def setUp(self):
        self.client.force_login(self.user)
        self.create_url = reverse("meal_create")
        self.data = {
            "name": "Chicken and rice",
            "entree": self.entree.pk,
            "additional_recipes": [self.side.pk],
        }

    def test_create_meal_and_open_its_recipes_from_dashboard(self):
        response = self.client.post(self.create_url, self.data)
        meal = Meal.objects.get()
        detail = reverse("meal_detail", args=[meal.pk])
        self.assertRedirects(response, detail)
        self.assertEqual(
            list(meal.components.values_list("variant_id", "is_entree")),
            [(self.entree.pk, True), (self.side.pk, False)],
        )
        dashboard = self.client.get(reverse("home"))
        self.assertContains(dashboard, f'href="{self.create_url}"')
        self.assertContains(dashboard, f'<a href="{detail}">Chicken and rice</a>', html=True, count=2)
        response = self.client.get(detail)
        self.assertContains(response, "Entrée")
        self.assertContains(response, f'href="{reverse("recipes:variant", args=[self.entree.pk])}"')
        self.assertContains(response, "Roast Chicken")
        self.assertContains(response, "Rice")

    def test_invalid_composition_does_not_create_meal(self):
        for changes in (
            {"additional_recipes": []},
            {"additional_recipes": [self.entree.pk, self.side.pk]},
            {"entree": self.other_variant.pk},
            {"additional_recipes": [self.other_variant.pk]},
        ):
            with self.subTest(changes=changes):
                response = self.client.post(self.create_url, self.data | changes)
                self.assertEqual(response.status_code, 400)
                self.assertFalse(Meal.objects.exists())

    def test_cook_meal_switches_recipes_and_records_history_only_on_finish(self):
        Revision.objects.create(
            variant=self.entree, ingredients="Chicken", instructions="Roast the chicken.",
        )
        Revision.objects.create(
            variant=self.side, ingredients="Rice", instructions="Simmer the rice.",
        )
        self.client.post(self.create_url, self.data)
        meal = Meal.objects.get()
        detail = reverse("meal_detail", args=[meal.pk])
        start = reverse("cook_meal", args=[meal.pk])
        side = reverse("cook_meal_recipe", args=[meal.pk, self.side.pk])
        entree = reverse("cook_meal_recipe", args=[meal.pk, self.entree.pk])
        finish = reverse("finish_cooking", args=[meal.pk])
        home = reverse("home")

        self.assertContains(self.client.get(detail), f'<a href="{start}">Start Cooking</a>', html=True)
        started = self.client.get(start, follow=True)
        self.assertContains(started, "Roast the chicken.")
        token = started.context["cooking_token"]
        response = self.client.get(side, {"cooking": token})
        self.assertContains(response, "Simmer the rice.")
        self.assertNotContains(response, "Roast the chicken.")
        self.assertContains(response, 'aria-current="page">Rice — Original</a>')
        self.assertContains(self.client.get(entree, {"cooking": token}), "Roast the chicken.")
        self.assertEqual(self.client.get(finish).status_code, 405)
        self.assertFalse(CookingHistoryEntry.objects.exists())

        self.assertFalse(CookedPreparation.objects.exists())
        response = self.client.post(finish, {"cooking": token}, follow=True)
        self.assertRedirects(response, home)
        self.assertContains(response, "Finished cooking Chicken and rice.")
        self.assertEqual(CookingHistoryEntry.objects.get(meal=meal).cooked_on, date.today())
        response = self.client.post(finish, {"cooking": token}, follow=True)
        self.assertContains(response, "Chicken and rice is already recorded as cooked today.")
        self.assertEqual(CookingHistoryEntry.objects.count(), 1)
        self.assertEqual(CookedPreparation.objects.count(), 2)

    def test_cooking_history_keeps_original_preparations_after_edits(self):
        first = Revision.objects.create(
            variant=self.entree, ingredients="Chicken", instructions="Roast slowly.",
        )
        second = Revision.objects.create(
            variant=self.side, ingredients="Rice", instructions="Simmer covered.",
        )
        Revision.objects.create(variant=self.salad, ingredients="Lettuce", instructions="Toss.")
        self.client.post(self.create_url, self.data)
        meal = Meal.objects.get()
        start = reverse("cook_meal", args=[meal.pk])
        finish = reverse("finish_cooking", args=[meal.pk])
        token = self.client.get(start, follow=True).context["cooking_token"]

        Revision.objects.create(variant=self.entree, ingredients="Chicken", instructions="Grill.")
        self.client.post(reverse("meal_edit", args=[meal.pk]), self.data | {
            "name": "Chicken and salad", "additional_recipes": [self.salad.pk],
        })
        old_side = reverse("cook_meal_recipe", args=[meal.pk, self.side.pk])
        old_entree = reverse("cook_meal_recipe", args=[meal.pk, self.entree.pk])
        self.assertContains(self.client.get(old_side, {"cooking": token}), "Simmer covered.")
        self.assertContains(self.client.get(old_entree, {"cooking": token}), "Roast slowly.")
        self.assertFalse(CookingHistoryEntry.objects.exists())

        self.assertRedirects(self.client.post(finish, {"cooking": token}), reverse("home"))
        entry = CookingHistoryEntry.objects.get(meal=meal)
        self.assertEqual(entry.meal_name_at_start, "Chicken and rice")
        self.assertEqual(
            list(entry.preparations.values_list("revision_id", "is_entree")),
            [(first.pk, True), (second.pk, False)],
        )
        self.entree.recipe.name = "Grilled Chicken"
        self.entree.recipe.save(update_fields=["name"])
        record = reverse("cooking_record", args=[meal.pk, entry.pk])
        self.assertContains(self.client.get(reverse("meal_detail", args=[meal.pk])), f'href="{record}"')
        response = self.client.get(record)
        self.assertContains(response, "Chicken and rice")
        self.assertContains(response, "Roast Chicken — Original")
        self.assertNotContains(response, "Grilled Chicken")
        self.assertContains(response, reverse("recipes:revision", args=[first.pk]))
        self.assertContains(response, reverse("recipes:revision", args=[second.pk]))

    def test_finish_requires_snapshot_and_preserves_a_same_day_history_entry(self):
        Revision.objects.create(variant=self.entree, ingredients="Chicken", instructions="Roast.")
        Revision.objects.create(variant=self.side, ingredients="Rice", instructions="Simmer.")
        self.client.post(self.create_url, self.data)
        meal = Meal.objects.get()
        other = Meal.objects.create(name="Another meal")
        finish = reverse("finish_cooking", args=[meal.pk])
        self.assertEqual(self.client.post(finish).status_code, 404)
        token = self.client.get(reverse("cook_meal", args=[meal.pk]), follow=True).context["cooking_token"]
        self.assertEqual(self.client.post(finish, {"cooking": token + "invalid"}).status_code, 404)
        other_finish = reverse("finish_cooking", args=[other.pk])
        self.assertEqual(self.client.post(other_finish, {"cooking": token}).status_code, 404)
        self.assertFalse(CookingHistoryEntry.objects.exists())

        entry = CookingHistoryEntry.objects.create(meal=meal, cooked_on=date.today())
        record = reverse("cooking_record", args=[meal.pk, entry.pk])
        self.assertContains(self.client.get(record), "No recipe preparations were recorded")
        self.assertRedirects(self.client.post(finish, {"cooking": token}), reverse("home"))
        self.assertEqual(CookingHistoryEntry.objects.get().pk, entry.pk)
        self.assertEqual(entry.preparations.count(), 2)

    def test_cooking_requires_an_active_meal_with_recipes_and_a_valid_component(self):
        self.client.post(self.create_url, self.data)
        meal = Meal.objects.get()
        unrelated = reverse("cook_meal_recipe", args=[meal.pk, self.salad.pk])
        self.assertEqual(self.client.get(unrelated).status_code, 404)
        legacy = Meal.objects.create(name="Name-only meal")
        meal.is_active = False
        meal.save(update_fields=["is_active"])
        for unavailable in (meal, legacy):
            with self.subTest(meal=unavailable):
                detail = reverse("meal_detail", args=[unavailable.pk])
                start = reverse("cook_meal", args=[unavailable.pk])
                finish = reverse("finish_cooking", args=[unavailable.pk])
                self.assertNotContains(self.client.get(detail), "Start Cooking")
                self.assertEqual(self.client.get(start).status_code, 404)
                self.assertEqual(self.client.post(finish).status_code, 404)
        self.assertFalse(CookingHistoryEntry.objects.exists())

    def test_cooking_requires_sign_in_and_finish_requires_csrf(self):
        self.client.post(self.create_url, self.data)
        meal = Meal.objects.get()
        start = reverse("cook_meal", args=[meal.pk])
        finish = reverse("finish_cooking", args=[meal.pk])
        self.client.logout()
        self.assertRedirects(self.client.get(start), f"{reverse('login')}?next={start}")
        self.assertRedirects(self.client.post(finish), f"{reverse('login')}?next={finish}")
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post(finish).status_code, 403)
        self.assertFalse(CookingHistoryEntry.objects.exists())

    def test_ingredient_review_uses_current_revisions_and_keeps_duplicates_separate(self):
        Revision.objects.create(
            variant=self.entree, ingredients="Old ingredient", instructions="Cook",
        )
        entree_revision = Revision.objects.create(
            variant=self.entree, ingredients="2 cups broth\n\n½ tsp salt", instructions="Roast",
        )
        side_revision = Revision.objects.create(
            variant=self.side, ingredients="2 cups broth\n1 cup rice", instructions="Simmer",
        )
        self.client.post(self.create_url, self.data)
        meal = Meal.objects.get()
        response = self.client.get(reverse("meal_detail", args=[meal.pk]))

        self.assertContains(response, "Ingredient Review")
        self.assertContains(response, "Shopping List")
        self.assertContains(response, "Copy Shopping List")
        self.assertContains(response, "dashboard/ingredient_review.js")
        self.assertContains(response, "2 cups broth", count=4)
        self.assertContains(response, f'<li data-shopping-key="{entree_revision.pk}-1">2 cups broth</li>', html=True)
        self.assertContains(response, f'<li data-shopping-key="{side_revision.pk}-1">2 cups broth</li>', html=True)
        self.assertContains(response, "½ tsp salt")
        self.assertNotContains(response, "Old ingredient")
        self.assertEqual(
            response.context["ingredient_groups"],
            [
                {"variant": self.entree, "items": [
                    {"key": f"{entree_revision.pk}-1", "text": "2 cups broth"},
                    {"key": f"{entree_revision.pk}-3", "text": "½ tsp salt"},
                ]},
                {"variant": self.side, "items": [
                    {"key": f"{side_revision.pk}-1", "text": "2 cups broth"},
                    {"key": f"{side_revision.pk}-2", "text": "1 cup rice"},
                ]},
            ],
        )
        self.assertFalse(CookingHistoryEntry.objects.exists())

    def test_suggestion_prefers_meal_with_recipes_over_never_cooked_name_only_meal(self):
        legacy = Meal.objects.create(name="Alphabetically first")
        self.client.post(self.create_url, self.data)
        composed = Meal.objects.get(name=self.data["name"])
        CookingHistoryEntry.objects.create(meal=composed, cooked_on=date.today())

        response = self.client.get(reverse("home"))
        self.assertEqual(response.context["dashboard"]["suggested_meal"]["pk"], composed.pk)
        self.assertContains(response, "with recipes attached was cooked least recently")
        form = response.context["mark_as_cooked_form"]
        self.assertEqual(form["meal"].value(), composed.pk)
        self.assertIn(legacy, form.fields["meal"].queryset)

        composed.is_active = False
        composed.save(update_fields=["is_active"])
        response = self.client.get(reverse("home"))
        self.assertEqual(response.context["dashboard"]["suggested_meal"]["pk"], legacy.pk)

    def test_suggestion_uses_recency_and_alphabetical_ties_among_meals_with_recipes(self):
        names = ["Chicken dinner", "Rice dinner", "Salad dinner"]
        for name in names:
            self.client.post(self.create_url, self.data | {"name": name})
        chicken, rice, salad = Meal.objects.filter(name__in=names)
        today = date.today()
        yesterday = today - timedelta(days=1)
        CookingHistoryEntry.objects.create(meal=chicken, cooked_on=yesterday)

        response = self.client.get(reverse("home"))
        self.assertEqual(response.context["dashboard"]["suggested_meal"]["pk"], rice.pk)

        CookingHistoryEntry.objects.create(meal=rice, cooked_on=yesterday)
        CookingHistoryEntry.objects.create(meal=salad, cooked_on=today)
        response = self.client.get(reverse("home"))
        self.assertEqual(response.context["dashboard"]["suggested_meal"]["pk"], chicken.pk)

    def test_browse_ranked_suggestions_without_recording_cooking_history(self):
        for name in ("Chicken dinner", "Rice dinner", "Salad dinner"):
            self.client.post(self.create_url, self.data | {"name": name})
        chicken, rice, salad = Meal.objects.all()
        Meal.objects.create(name="Name-only dinner")
        history = CookingHistoryEntry.objects.create(meal=rice, cooked_on=date.today())
        home = reverse("home")

        for position, meal in enumerate((chicken, salad, rice), start=1):
            with self.subTest(position=position):
                response = self.client.get(home, {"suggestion": position})
                self.assertEqual(response.context["dashboard"]["suggested_meal"]["pk"], meal.pk)
                self.assertEqual(response.context["mark_as_cooked_form"]["meal"].value(), meal.pk)
                if position < 3:
                    self.assertContains(response, "Suggest Another Meal")
                    self.assertContains(response, f'name="suggestion" value="{position + 1}"')
                else:
                    self.assertContains(response, "You’ve seen all the meal options.")
                    self.assertContains(response, f'<a href="{home}">Start over</a>', html=True)
                    self.assertNotContains(response, "Suggest Another Meal")

        invalid = self.client.post(
            f'{reverse("mark_as_cooked")}?suggestion=3',
            {"meal": rice.pk, "cooked_on": date.today() + timedelta(days=1)},
        )
        self.assertEqual(invalid.status_code, 400)
        self.assertEqual(invalid.context["dashboard"]["suggested_meal"]["pk"], rice.pk)
        self.assertEqual(list(CookingHistoryEntry.objects.all()), [history])

    def test_legacy_meal_opens_without_components_and_keeps_history(self):
        meal = Meal.objects.create(name="Legacy dinner")
        CookingHistoryEntry.objects.create(meal=meal, cooked_on=date.today())
        detail = reverse("meal_detail", args=[meal.pk])
        self.assertContains(self.client.get(reverse("home")), f'href="{detail}"')
        self.assertContains(self.client.get(detail), "No recipes have been added to this meal.")
        self.assertEqual(meal.cooking_history_entries.count(), 1)

    def test_edit_updates_name_and_components_on_same_meal(self):
        self.client.post(self.create_url, self.data)
        meal = Meal.objects.get()
        history = CookingHistoryEntry.objects.create(meal=meal, cooked_on=date.today())
        detail = reverse("meal_detail", args=[meal.pk])
        edit = reverse("meal_edit", args=[meal.pk])
        self.assertContains(self.client.get(detail), f'href="{edit}"')
        form = self.client.get(edit).context["form"]
        self.assertEqual(form["name"].value(), self.data["name"])
        self.assertEqual(form["entree"].value(), self.entree.pk)
        self.assertEqual(form["additional_recipes"].value(), [self.side.pk])

        updated = self.data | {
            "name": "Rice and salad", "entree": self.side.pk, "additional_recipes": [self.salad.pk],
        }
        self.assertRedirects(self.client.post(edit, updated), detail)
        meal.refresh_from_db()
        self.assertEqual(meal.name, "Rice and salad")
        self.assertEqual(
            list(meal.components.values_list("variant_id", "is_entree")),
            [(self.side.pk, True), (self.salad.pk, False)],
        )
        self.assertEqual(Meal.objects.count(), 1)
        self.assertEqual(meal.cooking_history_entries.get(), history)

    def test_legacy_meal_can_be_edited_from_saved_meals(self):
        meal = Meal.objects.create(name="Older dinner", is_active=False)
        history = CookingHistoryEntry.objects.create(meal=meal, cooked_on=date.today())
        detail = reverse("meal_detail", args=[meal.pk])
        edit = reverse("meal_edit", args=[meal.pk])
        dashboard = self.client.get(reverse("home"))
        self.assertIn(meal, dashboard.context["saved_meals"])
        self.assertContains(self.client.get(detail), f'href="{edit}"')
        self.assertRedirects(self.client.post(edit, self.data), detail)
        meal.refresh_from_db()
        self.assertEqual(meal.components.count(), 2)
        self.assertFalse(meal.is_active)
        self.assertEqual(meal.cooking_history_entries.get(), history)

    def test_invalid_edit_preserves_saved_name_and_recipes(self):
        self.client.post(self.create_url, self.data)
        meal = Meal.objects.get()
        edit = reverse("meal_edit", args=[meal.pk])
        response = self.client.post(edit, self.data | {"name": "Unsaved", "additional_recipes": []})
        self.assertEqual(response.status_code, 400)
        meal.refresh_from_db()
        self.assertEqual(meal.name, self.data["name"])
        self.assertEqual(meal.components.count(), 2)

    def test_meal_pages_and_creation_require_sign_in(self):
        meal = Meal.objects.create(name="Private meal")
        self.client.logout()
        edit = reverse("meal_edit", args=[meal.pk])
        for url in (self.create_url, reverse("meal_detail", args=[meal.pk]), edit):
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")
        self.assertRedirects(
            self.client.post(self.create_url, self.data),
            f"{reverse('login')}?next={self.create_url}",
        )
        self.assertRedirects(self.client.post(edit, self.data), f"{reverse('login')}?next={edit}")
        self.assertEqual(Meal.objects.count(), 1)


class CookingRecordRatingTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_user(username="operator"))
        self.meal = Meal.objects.create(name="Roast chicken")
        self.entry = CookingHistoryEntry.objects.create(meal=self.meal, cooked_on=date.today())
        self.record = reverse("cooking_record", args=[self.meal.pk, self.entry.pk])

    def test_can_save_change_and_clear_rating_on_one_cooking_record(self):
        older = CookingHistoryEntry.objects.create(
            meal=self.meal, cooked_on=date.today() - timedelta(days=1), rating=2,
        )
        self.assertContains(self.client.get(self.record), "No rating yet.")
        self.assertContains(self.client.get(reverse("home")), f'href="{self.record}"')
        for rating in (1, 5):
            with self.subTest(rating=rating):
                self.assertRedirects(self.client.post(self.record, {"rating": rating}), self.record)
                self.assertContains(self.client.get(self.record), f"Rated {rating} out of 5.")
                self.entry.refresh_from_db()
                self.assertEqual(self.entry.rating, rating)

        self.assertRedirects(self.client.post(self.record, {"rating": ""}), self.record)
        self.assertContains(self.client.get(self.record), "No rating yet.")
        self.entry.refresh_from_db()
        self.assertIsNone(self.entry.rating)
        older.refresh_from_db()
        self.assertEqual(older.rating, 2)

    def test_invalid_rating_leaves_saved_value_and_suggestions_intact(self):
        other = Meal.objects.create(name="Rice dinner")
        old_entry = CookingHistoryEntry.objects.create(
            meal=other, cooked_on=date.today() - timedelta(days=1), rating=1,
        )
        self.client.post(self.record, {"rating": 5})
        for value in (0, 6, "3.5"):
            with self.subTest(value=value):
                self.assertEqual(self.client.post(self.record, {"rating": value}).status_code, 400)
        self.entry.refresh_from_db()
        self.assertEqual(self.entry.rating, 5)
        home = self.client.get(reverse("home"))
        self.assertEqual(home.context["dashboard"]["suggested_meal"]["pk"], old_entry.meal_id)

    def test_rating_write_requires_sign_in_and_csrf(self):
        self.client.logout()
        self.assertRedirects(
            self.client.post(self.record, {"rating": 5}),
            f"{reverse('login')}?next={self.record}",
        )
        client = Client(enforce_csrf_checks=True)
        client.force_login(get_user_model().objects.get(username="operator"))
        self.assertEqual(client.post(self.record, {"rating": 5}).status_code, 403)
        self.entry.refresh_from_db()
        self.assertIsNone(self.entry.rating)


class HomeViewTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_user(username="operator"))

    def test_single_eligible_suggestion_shows_end_of_options(self):
        meal = Meal.objects.create(name="Only active dinner")
        Meal.objects.create(name="Inactive dinner", is_active=False)
        response = self.client.get(reverse("home"))
        self.assertEqual(response.context["dashboard"]["suggested_meal"]["pk"], meal.pk)
        self.assertContains(response, "You’ve seen all the meal options.")
        self.assertNotContains(response, "Suggest Another Meal")

    def test_home_page_displays_dashboard_summary(self):
        chicken_alfredo = Meal.objects.create(name="Chicken Alfredo")
        beef_tacos = Meal.objects.create(name="Beef Tacos with Spanish Rice")

        CookingHistoryEntry.objects.create(
            meal=chicken_alfredo,
            cooked_on=date(2026, 7, 21),
        )
        CookingHistoryEntry.objects.create(
            meal=beef_tacos,
            cooked_on=date(2026, 6, 30),
        )

        response = self.client.get(reverse("home"))

        mark_as_cooked_form = response.context["mark_as_cooked_form"]

        self.assertEqual(
            mark_as_cooked_form.initial["meal"],
            beef_tacos,
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "dashboard/home.html")
        self.assertContains(response, "<h1>Recipe Dashboard</h1>", html=True)
        self.assertContains(response, "Recently Cooked")
        self.assertContains(response, "Chicken Alfredo")
        self.assertContains(response, "July 21, 2026")
        self.assertContains(response, "Suggested Next Meal")
        self.assertContains(response, "Beef Tacos with Spanish Rice")
        self.assertContains(response, "Mark as Cooked")
        self.assertContains(response, 'type="date"')
        self.assertContains(response, f'action="{reverse("mark_as_cooked")}"')
        self.assertContains(response, "June 30, 2026")
        self.assertContains(
            response,
            "This active meal was cooked least recently.",
        )

    def test_home_page_prefers_an_active_meal_that_has_not_been_cooked(self):
        cooked_meal = Meal.objects.create(name="Apple Chicken")
        Meal.objects.create(name="Vegetable Curry")
        Meal.objects.create(name="Beef Stew")
        Meal.objects.create(name="Aardvark Pie", is_active=False)

        CookingHistoryEntry.objects.create(
            meal=cooked_meal,
            cooked_on=date(2026, 7, 21),
        )

        response = self.client.get(reverse("home"))

        suggested_meal = response.context["dashboard"]["suggested_meal"]

        self.assertEqual(suggested_meal["name"], "Beef Stew")
        self.assertIsNone(suggested_meal["last_cooked_on"])
        self.assertEqual(
            suggested_meal["reason"],
            "This active meal has not been cooked yet.",
        )

    def test_home_page_breaks_equal_cooking_dates_alphabetically(self):
        ziti = Meal.objects.create(name="Ziti")
        apple_chicken = Meal.objects.create(name="Apple Chicken")

        CookingHistoryEntry.objects.create(
            meal=ziti,
            cooked_on=date(2026, 7, 21),
        )
        CookingHistoryEntry.objects.create(
            meal=apple_chicken,
            cooked_on=date(2026, 7, 21),
        )

        response = self.client.get(reverse("home"))

        suggested_meal = response.context["dashboard"]["suggested_meal"]

        self.assertEqual(suggested_meal["name"], "Apple Chicken")
        self.assertEqual(suggested_meal["last_cooked_on"], date(2026, 7, 21))

    def test_home_page_displays_empty_dashboard_state(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No meals have been marked as cooked yet.")
        self.assertContains(response, "No active meals are available for suggestions yet.")


class CookingHistoryEntryModelTests(TestCase):
    def test_duplicate_meal_and_cooking_date_is_invalid(self):
        meal = Meal.objects.create(name="Beef Stew")

        CookingHistoryEntry.objects.create(
            meal=meal,
            cooked_on=date(2026, 7, 27),
        )

        duplicate_entry = CookingHistoryEntry(
            meal=meal,
            cooked_on=date(2026, 7, 27),
        )
        with self.assertRaises(ValidationError):
            duplicate_entry.full_clean()


class MarkAsCookedFormTests(TestCase):
    def test_form_lists_only_active_meals(self):
        active_meal = Meal.objects.create(name="Beef Stew")
        Meal.objects.create(name="Archived Tacos", is_active=False)

        form = MarkAsCookedForm()

        self.assertQuerySetEqual(
            form.fields["meal"].queryset,
            [active_meal],
        )

    def test_form_default_cooking_date_to_today(self):
        form = MarkAsCookedForm()

        self.assertEqual(
            form["cooked_on"].value(),
            date.today(),
        )

    def test_form_rejects_a_future_cooking_date(self):
        meal = Meal.objects.create(name="Beef Stew")
        future_date = date.today() + timedelta(days=1)

        form = MarkAsCookedForm(
            data={
                "meal": meal.pk,
                "cooked_on": future_date.isoformat(),
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn(
            "Cooking date cannot be in the future.",
            form.errors["cooked_on"],
        )

    def test_form_rejects_a_duplicate_meal_and_cooking_date(self):
        meal = Meal.objects.create(name="Beef Stew")
        cooked_on = date(2026, 7, 27)

        CookingHistoryEntry.objects.create(
            meal=meal,
            cooked_on=cooked_on,
        )

        form = MarkAsCookedForm(
            data={
                "meal": meal.pk,
                "cooked_on": cooked_on.isoformat(),
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("__all__", form.errors)

    def test_form_accepts_a_past_cooking_date(self):
        meal = Meal.objects.create(name="Beef Stew")
        past_date = date.today() - timedelta(days=1)

        form = MarkAsCookedForm(
            data={
                "meal": meal.pk,
                "cooked_on": past_date.isoformat(),
            }
        )
        self.assertTrue(form.is_valid(), form.errors)


class MarkAsCookedViewTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_user(username="operator"))

    def test_valid_submission_creates_history_and_redirects_home(self):
        meal = Meal.objects.create(name="Beef Stew")
        cooked_on = date(2026, 7, 27)

        response = self.client.post(
            reverse("mark_as_cooked"),
            data={
                "meal": meal.pk,
                "cooked_on": cooked_on.isoformat(),
            },
        )

        self.assertRedirects(response, reverse("home"))

        history_entry = CookingHistoryEntry.objects.get()
        self.assertEqual(history_entry.meal, meal)
        self.assertEqual(history_entry.cooked_on, cooked_on)

    def test_valid_submission_confirms_entry_and_updates_dashboard(self):
        meal = Meal.objects.create(name="Beef Stew")
        cooked_on = date(2026, 7, 27)

        response = self.client.post(
            reverse("mark_as_cooked"),
            data={
                "meal": meal.pk,
                "cooked_on": cooked_on.isoformat(),
            },
            follow=True,
        )

        self.assertContains(
            response,
            "Beef Stew was marked as cooked on July 27, 2026.",
        )
        self.assertContains(response, "Cooked on July 27, 2026")

    def test_invalid_submission_displays_errors_without_creating_history(self):
        meal = Meal.objects.create(name="Beef Stew")
        future_date = date.today() + timedelta(days=1)

        response = self.client.post(
            reverse("mark_as_cooked"),
            data={
                "meal": meal.pk,
                "cooked_on": future_date.isoformat(),
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertContains(
            response,
            "Cooking date cannot be in the future.",
            status_code=400,
        )
        self.assertFalse(CookingHistoryEntry.objects.exists())

    def test_mark_as_cooked_rejects_get_requests(self):
        response = self.client.get(reverse("mark_as_cooked"))

        self.assertEqual(response.status_code, 405)

