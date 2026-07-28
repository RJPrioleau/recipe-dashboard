from datetime import date

from django import forms

from .models import CookingHistoryEntry, Meal


class MarkAsCookedForm(forms.ModelForm):
    cooked_on = forms.DateField(
        initial=date.today(),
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
