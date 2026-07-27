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


class CookingHistoryEntry(models.Model):
    meal = models.ForeignKey(Meal, on_delete=models.PROTECT, related_name="cooking_history_entries")
    cooked_on = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-cooked_on", "-created_at"]
        verbose_name_plural = "cooking history entries"

        constraints = [
            models.UniqueConstraint(
                fields=["meal", "cooked_on"],
                name="unique_cooking_history_meal_date",
            ),
        ]

    def __str__(self):
        return f"{self.meal} cooked on {self.cooked_on}"