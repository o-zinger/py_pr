from django.urls import path
from . import views

urlpatterns = [
    path("", views.startseite, name="startseite"),
    path("notiz/<int:pk>/", views.notiz_detail, name="notiz_detail"),
    path("about/", views.about, name="about"),
    # URL /hallo/kontakt/ -> function views.kontakt; name is used in {% url 'kontakt' %}
    path("kontakt/", views.kontakt, name="kontakt"),
    # <slug:slug> matches letters, digits, "-" and "_" and passes it to the view as "slug"
    path("seite/<slug:slug>/", views.seite_detail, name="seite_detail"),
    # Media picker popup for the editor (admin users only)
    path("medien/auswahl/", views.medien_auswahl, name="medien_auswahl"),
    path("404/", views.notfound, name="404-page-not-found"),
]
