"""Forms of the notes app."""
from django import forms

from .models import Kontaktanfrage, Medium

# Tailwind classes shared by all input fields
INPUT_CLASSES = (
    "w-full rounded-lg border border-gray-300 px-3 py-2 "
    "focus:outline-none focus:ring-2 focus:ring-purple-500"
)


class KontaktForm(forms.ModelForm):
    """Contact form built from the Kontaktanfrage model.

    A ModelForm reads the fields from the model, so labels, max lengths and
    email validation come from models.py automatically. Calling form.save()
    stores the data as a new Kontaktanfrage row.
    """

    class Meta:
        model = Kontaktanfrage
        # Only these fields are shown; "erstellt" and "gelesen" are set by the system
        fields = ["name", "email", "nachricht"]
        # Widgets decide which HTML element is rendered for each field
        widgets = {
            "name": forms.TextInput(attrs={"class": INPUT_CLASSES}),
            "email": forms.EmailInput(attrs={"class": INPUT_CLASSES}),
            "nachricht": forms.Textarea(attrs={"class": INPUT_CLASSES, "rows": 6}),
        }


class MediumUploadForm(forms.ModelForm):
    """Upload form shown at the top of the media picker popup."""

    class Meta:
        model = Medium
        fields = ["titel", "datei", "alt_text", "bildunterschrift"]
        widgets = {
            "titel": forms.TextInput(attrs={"class": INPUT_CLASSES}),
            "alt_text": forms.TextInput(attrs={"class": INPUT_CLASSES}),
            "bildunterschrift": forms.TextInput(attrs={"class": INPUT_CLASSES}),
        }
