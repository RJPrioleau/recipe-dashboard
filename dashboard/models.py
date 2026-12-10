from django.db import models


class Meal(models.Model):
    name = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class MealComponent(models.Model):
    meal = models.ForeignKey(Meal, on_delete=models.CASCADE, related_name="components")
    variant = models.ForeignKey("recipes.Variant", on_delete=models.PROTECT)
    is_entree = models.BooleanField(default=False)

    class Meta:
        ordering = ["-is_entree", "pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["meal", "variant"], name="unique_variant_per_meal",
            ),
            models.UniqueConstraint(
                fields=["meal"], condition=models.Q(is_entree=True),
                name="one_entree_per_meal",
            ),
        ]


class CookingHistoryEntry(models.Model):
    meal = models.ForeignKey(Meal, on_delete=models.PROTECT, related_name="cooking_history_entries")
    cooked_on = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    meal_name_at_start = models.CharField(max_length=200, blank=True)
    rating = models.PositiveSmallIntegerField(
        choices=[(value, str(value)) for value in range(1, 6)], blank=True, null=True,
    )

    class Meta:
        ordering = ["-cooked_on", "-created_at"]
        verbose_name_plural = "cooking history entries"

        constraints = [
            models.UniqueConstraint(
                fields=["meal", "cooked_on"],
                name="unique_cooking_history_meal_date",
            ),
            models.CheckConstraint(
                condition=models.Q(rating__isnull=True) | models.Q(rating__range=(1, 5)),
                name="cooking_history_rating_1_to_5",
            ),
        ]

    def __str__(self):
        return f"{self.meal_name_at_start or self.meal} cooked on {self.cooked_on}"


class CookedPreparation(models.Model):
    entry = models.ForeignKey(
        CookingHistoryEntry, on_delete=models.CASCADE, related_name="preparations",
    )
    revision = models.ForeignKey("recipes.Revision", on_delete=models.PROTECT)
    recipe_name = models.CharField(max_length=200)
    variant_name = models.CharField(max_length=200)
    is_entree = models.BooleanField()

    class Meta:
        ordering = ["pk"]
