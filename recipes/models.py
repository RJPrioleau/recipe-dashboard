from django.db import models
from django.db.models import Q


class Collection(models.Model):
    name = models.CharField(max_length=200, unique=True)

    class Meta:
        ordering = ["name", "pk"]

    def __str__(self):
        return self.name


class Recipe(models.Model):
    name = models.CharField(max_length=200)
    collection = models.ForeignKey(
        Collection, on_delete=models.PROTECT, related_name="recipes"
    )

    class Meta:
        ordering = ["name", "pk"]

    def __str__(self):
        return self.name


class Variant(models.Model):
    recipe = models.ForeignKey(
        Recipe, on_delete=models.PROTECT, related_name="variants"
    )
    name = models.CharField(max_length=200)
    is_default = models.BooleanField(default=False)

    class Meta:
        ordering = ["-is_default", "name", "pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["recipe", "name"], name="unique_variant_name_per_recipe"
            ),
            models.UniqueConstraint(
                fields=["recipe"], condition=Q(is_default=True),
                name="one_default_variant_per_recipe",
            ),
        ]

    def __str__(self):
        return f"{self.recipe} — {self.name}"


class Revision(models.Model):
    variant = models.ForeignKey(
        Variant, on_delete=models.PROTECT, related_name="revisions"
    )
    yield_text = models.CharField("yield / servings", max_length=200, blank=True)
    ingredients = models.TextField()
    instructions = models.TextField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return f"{self.variant} — revision {self.pk}"
