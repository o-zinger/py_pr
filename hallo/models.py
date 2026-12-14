"""Datenmodelle der Notizen-App."""
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse, reverse_lazy
from django.utils.text import slugify
from django_prose_editor.fields import ProseEditorField

RTE_EXTENSIONS = {
    # Image with optional caption; the "Browse..." button in the image dialog
    # opens the media picker (views.medien_auswahl) in a popup window.
    # reverse_lazy: the URL is resolved later, when urls.py is already loaded.
    "Figure": {"pickerUrl": reverse_lazy("medien_auswahl")},
    "Image": True,
    "Caption": True,
    # Adds a "Block style" dropdown to the editor menu. When the cursor is on an
    # image, one of these CSS classes can be set on its <figure>. The classes are
    # defined in hallo/static/hallo/src/input.css.
    "NodeClass": {
        "cssClasses": {
            "figure": {
                "title": "Bild",
                "cssClasses": [
                    {"className": "bild-klein", "title": "Klein (zentriert)"},
                    {"className": "bild-mittel", "title": "Mittel (zentriert)"},
                    {"className": "bild-links", "title": "Links, Text daneben"},
                    {"className": "bild-rechts", "title": "Rechts, Text daneben"},
                    {"className": "bild-rund", "title": "Rund"},
                    {"className": "bild-preview", "title": "Notes preview"},
                ],
            },
        },
    },
    "Bold": True,
    "Italic": True,
    "Underline": True,
    "Heading": {"levels": [2, 3]},
    "BulletList": True,
    "OrderedList": True,
    "ListItem": True,
    "Blockquote": True,
    "Link": True,
    "History": True,
    "HTML": True,
}


class Medium(models.Model):
    """An image in the media library; can be inserted into editor texts."""

    titel = models.CharField("Titel", max_length=100)
    # Files are stored under media/medien/<year>/<month>/
    datei = models.ImageField("Bilddatei", upload_to="medien/%Y/%m/")
    alt_text = models.CharField(
        "Alternativtext",
        max_length=200,
        blank=True,
        help_text="Beschreibt das Bild für Screenreader und Suchmaschinen.",
    )
    bildunterschrift = models.CharField("Bildunterschrift", max_length=200, blank=True)
    hochgeladen = models.DateTimeField("Hochgeladen", auto_now_add=True)

    class Meta:
        verbose_name = "Medium"
        verbose_name_plural = "Medien"
        ordering = ["-hochgeladen"]

    def __str__(self):
        return self.titel


class Notiz(models.Model):
    titel = models.CharField(max_length=100)
    text = ProseEditorField(extensions=RTE_EXTENSIONS, sanitize=True)
    bild = models.ImageField(upload_to="notizen/", blank=True, null=True)
    erstellt = models.DateTimeField(auto_now_add=True)
    veroeffentlicht = models.BooleanField("Veröffentlicht", default=True)

    def __str__(self):
        return self.titel


class UeberMich(models.Model):
    """Inhalt der „Über mich“-Seite; nur ein Eintrag vorgesehen."""

    titel = models.CharField(max_length=100, default="Über mich")
    text = ProseEditorField(extensions=RTE_EXTENSIONS, sanitize=True)
    bild = models.ImageField(upload_to="ueber_mich/", blank=True, null=True)

    class Meta:
        verbose_name = "Über mich"
        verbose_name_plural = "Über mich"

    def __str__(self):
        return self.titel

class NotFound(models.Model):
    """Error 404."""

    titel = models.CharField(max_length=100, default="Seite nicht gefunden")
    text = ProseEditorField(extensions=RTE_EXTENSIONS, sanitize=True)
    #bild = models.ImageField(upload_to="ueber_mich/", blank=True, null=True)

    class Meta:
        verbose_name = "Seite nicht gefunden"
        verbose_name_plural = "Seite nicht gefunden"

    def __str__(self):
        return self.titel


class Kontaktanfrage(models.Model):
    """A message sent through the contact form; one database row per message."""

    # Each attribute becomes a column in the table "hallo_kontaktanfrage".
    # The first argument is the label shown in the form and in the admin.
    name = models.CharField("Name", max_length=100)
    email = models.EmailField("E-Mail")  # Django checks that the value looks like an email address
    nachricht = models.TextField("Nachricht")
    erstellt = models.DateTimeField(auto_now_add=True)  # filled automatically when the row is created
    gelesen = models.BooleanField("Gelesen", default=False)  # checkbox in the admin to mark as read

    class Meta:
        verbose_name = "Kontaktanfrage"
        verbose_name_plural = "Kontaktanfragen"
        ordering = ["-erstellt"]  # newest first everywhere

    def __str__(self):
        # Text Django shows for this object, e.g. in the admin list
        return f"{self.name} ({self.email})"


class Seite(models.Model):
    """A content page created in the admin, shown at /hallo/seite/<slug>/."""

    titel = models.CharField("Titel", max_length=100)
    # Slug = the part of the URL, e.g. "impressum" in /hallo/seite/impressum/.
    # unique=True: two pages cannot have the same URL.
    slug = models.SlugField(
        "Adresse (Slug)",
        max_length=100,
        unique=True,
        blank=True,
        help_text="Teil der URL, z. B. „impressum“. Leer lassen = aus dem Titel erzeugen.",
    )
    # Parent page: subpages appear in the parent's dropdown menu and sidebar.
    # ForeignKey("self") = link to another row of the same table.
    # SET_NULL: if the parent is deleted, its subpages become top-level pages.
    # related_name: parent.unterseiten.all() returns all subpages.
    # limit_choices_to: the admin dropdown offers only top-level pages (max. 2 levels).
    eltern = models.ForeignKey(
        "self",
        verbose_name="Übergeordnete Seite",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="unterseiten",
        limit_choices_to={"eltern__isnull": True},
        help_text="Leer = Hauptseite im Menü. Sonst erscheint die Seite im Untermenü.",
    )
    text = ProseEditorField("Text", extensions=RTE_EXTENSIONS, sanitize=True, blank=True)
    bild = models.ImageField("Bild", upload_to="seiten/", blank=True, null=True)
    # Unpublished pages return 404 on the website but stay editable in the admin
    veroeffentlicht = models.BooleanField("Veröffentlicht", default=True)
    im_menue = models.BooleanField("Im Menü anzeigen", default=True)
    # Smaller number = further left in the menu
    reihenfolge = models.PositiveIntegerField("Reihenfolge", default=0)
    aktualisiert = models.DateTimeField("Zuletzt geändert", auto_now=True)  # updated on every save

    class Meta:
        verbose_name = "Seite"
        verbose_name_plural = "Seiten"
        ordering = ["reihenfolge", "titel"]

    def __str__(self):
        return self.titel

    def clean(self):
        # Validation run by admin forms before saving; errors appear at the field
        if self.eltern_id:
            if self.eltern_id == self.pk:
                raise ValidationError({"eltern": "Eine Seite kann nicht ihre eigene Unterseite sein."})
            if self.pk and self.unterseiten.exists():
                raise ValidationError(
                    {"eltern": "Diese Seite hat selbst Unterseiten und kann deshalb keine Unterseite werden."}
                )

    def save(self, *args, **kwargs):
        # Fill the slug from the title if it was left empty, e.g. "Über uns" -> "uber-uns"
        if not self.slug:
            self.slug = slugify(self.titel)
        super().save(*args, **kwargs)  # the actual database write

    def get_absolute_url(self):
        # Builds the page URL from the route name in urls.py; the admin uses this
        # for its "Auf der Website anzeigen" button
        return reverse("seite_detail", kwargs={"slug": self.slug})
