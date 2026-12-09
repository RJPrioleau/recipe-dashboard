from datetime import date
from urllib.parse import urlencode

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from dashboard.models import CookingHistoryEntry, Meal
from recipes.models import Collection, Recipe, Revision, Variant


class LoginProtectionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.collection = Collection.objects.create(name="Sauces")
        cls.recipe = Recipe.objects.create(name="Private recipe", collection=cls.collection)
        cls.variant = Variant.objects.create(recipe=cls.recipe, name="Original", is_default=True)
        cls.original = Revision.objects.create(
            variant=cls.variant, ingredients="Original ingredients", instructions="Mix",
        )
        cls.current = Revision.objects.create(
            variant=cls.variant, ingredients="Current ingredients", instructions="Whisk",
        )
        cls.meal = Meal.objects.create(name="Private meal")
        get_user_model().objects.create_user(username="operator", password="test-password")

    def test_signed_out_pages_redirect_to_login(self):
        pages = [
            reverse("home"),
            reverse("recipes:list"),
            reverse("recipes:add"),
            reverse("recipes:create"),
            reverse("recipes:collections"),
            reverse("recipes:collection_create"),
            reverse("recipes:collection_edit", args=[self.collection.pk]),
            reverse("recipes:detail", args=[self.recipe.pk]),
            reverse("recipes:variant_create"),
            reverse("recipes:variant", args=[self.variant.pk]),
            reverse("recipes:edit", args=[self.variant.pk]),
            reverse("recipes:history", args=[self.variant.pk]),
            reverse("recipes:revision", args=[self.original.pk]),
        ]
        for page in pages:
            with self.subTest(page=page):
                self.assertRedirects(self.client.get(page), f"{reverse('login')}?next={page}")

    def test_signed_out_posts_cannot_change_data(self):
        preparation = {"ingredients": "New ingredients", "instructions": "Mix"}
        writes = [
            ("mark_as_cooked", [], {"meal": self.meal.pk, "cooked_on": date.today()}),
            ("recipes:collection_create", [], {"name": "New collection"}),
            ("recipes:collection_edit", [self.collection.pk], {"name": "Renamed"}),
            ("recipes:create", [], {
                **preparation, "recipe_name": "New recipe", "collection": self.collection.pk,
                "variant_name": "Original",
            }),
            ("recipes:variant_create", [], {
                **preparation, "recipe": self.recipe.pk, "variant_name": "New variant",
            }),
            ("recipes:edit", [self.variant.pk], {
                **preparation, "previous_revision": self.current.pk,
            }),
            ("recipes:restore", [self.original.pk], {}),
        ]
        for name, args, data in writes:
            with self.subTest(action=name):
                url = reverse(name, args=args)
                self.assertRedirects(self.client.post(url, data), f"{reverse('login')}?next={url}")

        self.assertEqual(Collection.objects.count(), 1)
        self.collection.refresh_from_db()
        self.assertEqual(self.collection.name, "Sauces")
        self.assertEqual(Recipe.objects.count(), 1)
        self.assertEqual(Variant.objects.count(), 1)
        self.assertEqual(Revision.objects.count(), 2)
        self.assertFalse(CookingHistoryEntry.objects.exists())

    def test_login_returns_to_requested_page_and_logout_ends_access(self):
        page = reverse("recipes:detail", args=[self.recipe.pk])
        login = reverse("login")
        logout = reverse("logout")
        login_with_next = f"{login}?{urlencode({'next': page}, safe='/')}"
        self.assertContains(self.client.get(login_with_next), f'value="{page}"')
        response = self.client.post(login, {
            "username": "operator", "password": "test-password", "next": page,
        }, follow=True)
        self.assertRedirects(response, page)
        self.assertContains(response, self.recipe.name)
        self.assertContains(response, f'action="{logout}"')
        self.assertEqual(self.client.get(logout).status_code, 405)
        self.assertRedirects(self.client.post(logout), login)
        self.assertRedirects(self.client.get(page), login_with_next)

    def test_admin_keeps_its_own_login(self):
        admin = reverse("admin:index")
        self.assertRedirects(self.client.get(admin), f"{reverse('admin:login')}?next={admin}")
