"""Admin-Konfiguration für die Notizen-App."""
from django.contrib import admin

from django.utils.html import format_html

from .models import Kontaktanfrage, Medium, Notiz, Seite, UeberMich, NotFound


@admin.register(Notiz)
class NotizAdmin(admin.ModelAdmin):
    list_display = ("titel", "erstellt", "bild", "veroeffentlicht")
    # Checkbox can be toggled directly in the list
    list_editable = ("veroeffentlicht",)
    search_fields = ("titel", "text")
    list_filter = ("veroeffentlicht", "erstellt")



@admin.register(UeberMich)
class UeberMichAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not UeberMich.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(NotFound)
class NotFoundAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not NotFound.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Kontaktanfrage)
class KontaktanfrageAdmin(admin.ModelAdmin):
    # Columns in the list view
    list_display = ("name", "email", "erstellt", "gelesen")
    # Checkbox "gelesen" can be toggled directly in the list
    list_editable = ("gelesen",)
    list_filter = ("gelesen", "erstellt")
    search_fields = ("name", "email", "nachricht")
    # Sent data is shown but cannot be changed in the admin
    readonly_fields = ("name", "email", "nachricht", "erstellt")

    def has_add_permission(self, request):
        # Messages only come from the website form
        return False


@admin.register(Seite)
class SeiteAdmin(admin.ModelAdmin):
    list_display = ("titel", "eltern", "slug", "veroeffentlicht", "im_menue", "reihenfolge", "aktualisiert")
    # Toggle and reorder directly in the list without opening each page
    list_editable = ("veroeffentlicht", "im_menue", "reihenfolge")
    list_filter = ("eltern", "veroeffentlicht", "im_menue")
    search_fields = ("titel", "text")
    # Fills the slug field live in the browser while typing the title
    prepopulated_fields = {"slug": ("titel",)}
    # Groups the edit form into sections
    fieldsets = (
        (None, {"fields": ("titel", "slug", "text", "bild")}),
        ("Anzeige", {"fields": ("eltern", "veroeffentlicht", "im_menue", "reihenfolge")}),
    )


@admin.register(Medium)
class MediumAdmin(admin.ModelAdmin):
    list_display = ("vorschau", "titel", "alt_text", "hochgeladen")
    list_display_links = ("vorschau", "titel")  # both columns open the edit form
    search_fields = ("titel", "alt_text", "bildunterschrift")
    readonly_fields = ("vorschau_gross", "hochgeladen")

    # Methods can be used as columns/fields; they return HTML for the image preview.
    # format_html escapes the values, so file names cannot inject HTML.
    @admin.display(description="Vorschau")
    def vorschau(self, obj):
        return format_html(
            '<img src="{}" style="height:60px;width:90px;object-fit:cover;border-radius:4px">',
            obj.datei.url,
        )

    @admin.display(description="Vorschau")
    def vorschau_gross(self, obj):
        if not obj.datei:
            return "–"
        return format_html('<img src="{}" style="max-width:400px;border-radius:6px">', obj.datei.url)
