from datetime import date

from django.core.exceptions import ValidationError

from django.test import TestCase
from django.urls import reverse

from .models import CookingHistoryEntry, Meal


class HomeViewTests(TestCase):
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

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "dashboard/home.html")
        self.assertContains(response, "<h1>Recipe Dashboard</h1>", html=True)
        self.assertContains(response, "Recently Cooked")
        self.assertContains(response, "Chicken Alfredo")
        self.assertContains(response, "July 21, 2026")
        self.assertContains(response, "Suggested Next Meal")
        self.assertContains(response, "Beef Tacos with Spanish Rice")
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
