from datetime import date

from django import forms
from django.db import transaction

from recipes.models import Variant

from .models import CookingHistoryEntry, Meal, MealComponent


class SavedMealForm(forms.ModelForm):
    entree = forms.ModelChoiceField(queryset=Variant.objects.none(), label="Entrée")
    additional_recipes = forms.ModelMultipleChoiceField(
        queryset=Variant.objects.none(),
        widget=forms.CheckboxSelectMultiple,
        help_text="Choose at least one recipe other than the entrée.",
    )

    class Meta:
        model = Meal
        fields = ["name"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        choices = Variant.objects.filter(is_default=True).select_related(
            "recipe",
        ).order_by("recipe__name", "pk")
        self.fields["entree"].queryset = choices
        self.fields["additional_recipes"].queryset = choices
        if self.instance.pk:
            components = list(self.instance.components.all())
            self.initial["entree"] = next(
                (component.variant_id for component in components if component.is_entree),
                None,
            )
            self.initial["additional_recipes"] = [
                component.variant_id for component in components if not component.is_entree
            ]

    def clean(self):
        cleaned = super().clean()
        entree = cleaned.get("entree")
        additional = cleaned.get("additional_recipes")
        if entree and additional is not None and entree in additional:
            self.add_error("additional_recipes", "The entrée can only appear once in the meal.")
        return cleaned

    @transaction.atomic
    def save_meal(self):
        meal = self.save(commit=False)
        if meal.pk:
            meal.save(update_fields=["name", "updated_at"])
            meal.components.all().delete()
        else:
            meal.save()
        MealComponent.objects.bulk_create([
            MealComponent(meal=meal, variant=self.cleaned_data["entree"], is_entree=True),
            *[
                MealComponent(meal=meal, variant=variant)
                for variant in self.cleaned_data["additional_recipes"]
            ],
        ])
        return meal


class CookingRecordRatingForm(forms.ModelForm):
    class Meta:
        model = CookingHistoryEntry
        fields = ["rating"]


class MarkAsCookedForm(forms.ModelForm):
    cooked_on = forms.DateField(
        initial=date.today,
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    class Meta:
        model = CookingHistoryEntry
        fields = ["meal", "cooked_on"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["meal"].queryset = Meal.objects.filter(is_active=True)

    def clean_cooked_on(self):
        cooked_on = self.cleaned_data["cooked_on"]

        if cooked_on > date.today():
            raise forms.ValidationError(
                "Cooking date cannot be in the future."
            )

        return cooked_on
