from datetime import date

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
            "This is the first active saved meal alphabetically.",
        )

    def test_home_page_displays_empty_dashboard_state(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No meals have been marked as cooked yet.")
        self.assertContains(response, "No active meals are available for suggestions yet.")
