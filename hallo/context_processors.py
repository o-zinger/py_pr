"""Context processors: add variables to every template automatically.

Registered in config/settings.py under TEMPLATES -> OPTIONS -> context_processors.
Django calls each function on every render() and merges the returned dict
into the template context, so base.html can use "menue_seiten" on all pages.
"""
from django.db.models import Prefetch

from .models import Seite


def menue_seiten(request):
    # Subpages shown in a dropdown: published and marked for the menu
    sichtbare_unterseiten = Seite.objects.filter(veroeffentlicht=True, im_menue=True)

    # Top-level pages only (no parent). Prefetch loads all their visible subpages
    # in one extra query and stores them as "menue_kinder" on each page,
    # instead of one query per page in the template.
    seiten = Seite.objects.filter(
        veroeffentlicht=True, im_menue=True, eltern__isnull=True
    ).prefetch_related(
        Prefetch("unterseiten", queryset=sichtbare_unterseiten, to_attr="menue_kinder")
    )
    return {"menue_seiten": seiten}
