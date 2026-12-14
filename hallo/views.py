"""Views of the notes app: each function receives a request and returns a page."""
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import KontaktForm, MediumUploadForm
from .models import Medium, NotFound, Notiz, Seite, UeberMich


def startseite(request):
    # filter() keeps only rows matching the condition: unpublished notes are hidden
    notizen = Notiz.objects.filter(veroeffentlicht=True).order_by("-erstellt")
    return render(request, "hallo/startseite.html", {"notizen": notizen})


def notiz_detail(request, pk):
    # Unpublished notes give 404 even if someone knows the URL
    notiz = get_object_or_404(Notiz, pk=pk, veroeffentlicht=True)
    return render(request, "hallo/notiz_detail.html", {"notiz": notiz})

def notfound(request, exception=None):
    """Custom 404 page with title and text from the admin ("Seite nicht gefunden").

    Used in two ways:
    - as handler404 in config/urls.py: Django calls it for every unknown URL
      and passes the "exception"; only active when DEBUG = False
    - via /hallo/404/ to preview the page while DEBUG = True
    """
    notfound = NotFound.objects.first()
    # status=404 tells browsers and search engines that the page does not exist
    return render(request, "hallo/404.html", {"notfound": notfound}, status=404)

def about(request):
    ueber_mich = UeberMich.objects.first()
    return render(request, "hallo/about.html", {"ueber_mich": ueber_mich})

def seite_detail(request, slug):
    # "slug" comes from the URL; only published pages are found, others give 404
    seite = get_object_or_404(Seite, slug=slug, veroeffentlicht=True)

    # Sidebar: the top-level page of this section and its published subpages.
    # On a parent page that is the page itself; on a subpage it is its parent.
    hauptseite = seite.eltern or seite
    unterseiten = hauptseite.unterseiten.filter(veroeffentlicht=True)

    return render(
        request,
        "hallo/seite_detail.html",
        {"seite": seite, "hauptseite": hauptseite, "unterseiten": unterseiten},
    )

def kontakt(request):
    """Show the contact form (GET) and process it after submit (POST)."""
    if request.method == "POST":
        # Form was submitted: fill the form with the sent data
        form = KontaktForm(request.POST)

        # is_valid() runs all checks (required fields, email format, max length)
        if form.is_valid():
            form.save()  # creates a new Kontaktanfrage row in the database

            # One-time message, displayed on the next page (see base.html)
            messages.success(request, "Danke! Deine Nachricht wurde gesendet.")

            # Redirect after a successful POST, so reloading the page
            # does not send the form a second time
            return redirect("kontakt")

        # Invalid: fall through and show the form again, now with error messages
    else:
        # Page opened normally: show an empty form
        form = KontaktForm()

    return render(request, "hallo/kontakt.html", {"form": form})


# Only logged-in admin users may open this page; others are sent to the admin login
@staff_member_required
def medien_auswahl(request):
    """Media picker popup opened by the editor's "Browse..." button.

    The editor opens this page with ?CKEditorFuncNum=<number>. When an image is
    clicked, the page calls window.opener.CKEDITOR.tools.callFunction(number, url, data)
    (see medien_auswahl.html), which fills the editor's image dialog.
    """
    # Number the editor uses to find the dialog waiting for the result
    func_num = request.GET.get("CKEditorFuncNum", "")

    if request.method == "POST":
        # request.FILES holds uploaded files; forms with files need it in addition to POST
        form = MediumUploadForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            # Back to the same popup (keeping the number), now with the new image in the list
            return redirect(f"{request.path}?CKEditorFuncNum={func_num}")
    else:
        form = MediumUploadForm()

    return render(
        request,
        "hallo/medien_auswahl.html",
        {"medien": Medium.objects.all(), "form": form, "func_num": func_num},
    )
