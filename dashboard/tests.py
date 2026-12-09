from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .forms import MarkAsCookedForm
from .models import CookingHistoryEntry, Meal


class HomeViewTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_user(username="operator"))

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

