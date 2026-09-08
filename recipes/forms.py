from django import forms

from .models import Collection, Recipe, Revision, Variant


class CollectionForm(forms.ModelForm):
    class Meta:
        model = Collection
        fields = ["name"]


class PreparationForm(forms.ModelForm):
    class Meta:
        model = Revision
        fields = ["yield_text", "ingredients", "instructions", "notes"]
        widgets = {
            "ingredients": forms.Textarea(attrs={"rows": 12}),
            "instructions": forms.Textarea(attrs={"rows": 8}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }
        help_texts = {
            "yield_text": "Optional, for example: 6 servings or 2 cups.",
            "ingredients": "Enter one ingredient per line, including its quantity.",
            "instructions": "Type or paste the complete preparation instructions.",
            "notes": "Optional.",
        }


class NewRecipeForm(PreparationForm):
    recipe_name = forms.CharField(max_length=200, label="Recipe name")
    collection = forms.ModelChoiceField(queryset=Collection.objects.all())
    variant_name = forms.CharField(
        max_length=200, initial="Original", label="Default preparation name",
        help_text="For example: Wing Ranch. You can add other variants later.",
    )
    field_order = [
        "recipe_name", "collection", "variant_name", "yield_text",
        "ingredients", "instructions", "notes",
    ]


class NewVariantForm(PreparationForm):
    recipe = forms.ModelChoiceField(
        queryset=Recipe.objects.select_related("collection"),
        label="Belongs to recipe",
        help_text="This variant uses the selected recipe's collection.",
    )
    variant_name = forms.CharField(
        max_length=200, label="Variant name", help_text="For example: Half Batch.",
    )
    field_order = [
        "recipe", "variant_name", "yield_text", "ingredients", "instructions", "notes",
    ]

    def clean(self):
        cleaned = super().clean()
        recipe, name = cleaned.get("recipe"), cleaned.get("variant_name")
        if recipe and name and Variant.objects.filter(recipe=recipe, name=name).exists():
            self.add_error("variant_name", "This recipe already has a variant with this name.")
        return cleaned


class EditPreparationForm(PreparationForm):
    previous_revision = forms.IntegerField(widget=forms.HiddenInput)
