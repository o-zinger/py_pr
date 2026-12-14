# My Notes — a Django website

A learning project: notes with images, an "Über mich" page, admin-managed pages,
a media library and a contact form. Everything runs inside DDEV.

## Getting started

```bash
ddev start              # starts the container; Django's runserver starts automatically
ddev exec npm run dev   # second terminal: Tailwind in watch mode
```

Website: `/hallo/`, admin: `/admin/`.

The Django dev server is started by DDEV itself (`web_extra_daemons` in
`.ddev/config.yaml`), so there is no need to run `runserver` by hand.

## How it works (the request path)

When the browser opens a page, the request passes through several files in turn:

```
Browser → /hallo/kontakt/
   → config/urls.py      "hallo/..." is handed over to the hallo app
   → hallo/urls.py       matches "kontakt/" and calls the kontakt function
   → hallo/views.py      decides what to do (show the form or process it)
   → hallo/forms.py      defines the form fields and validates the data
   → hallo/models.py     defines the database tables
   → templates/…html     renders the HTML page
Browser ← finished HTML
```

### 1. URLs — which address calls which function

- `config/urls.py` — the main URL file. `path("hallo/", include("hallo.urls"))`
  passes everything starting with `/hallo/` to the `hallo` app.
- `hallo/urls.py` — the app's URLs:

| URL | Function in `views.py` | Name (for `{% url %}`) |
|---|---|---|
| `/hallo/` | `startseite` | `startseite` |
| `/hallo/notiz/<id>/` | `notiz_detail` | `notiz_detail` |
| `/hallo/about/` | `about` | `about` |
| `/hallo/kontakt/` | `kontakt` | `kontakt` |
| `/hallo/seite/<slug>/` | `seite_detail` | `seite_detail` |
| `/hallo/medien/auswahl/` | `medien_auswahl` | `medien_auswahl` |
| `/hallo/404/` | `notfound` | `404-page-not-found` |

Templates link by name, not by address: `{% url 'kontakt' %}`.
If an address changes later, all links update automatically.

### 2. Views — what happens

A function in `views.py` receives the request (`request`) and returns a page.
Usually it:

1. loads data from the database (`Notiz.objects.filter(...)`),
2. passes it to the template as a dict (`{"notizen": notizen}`),
3. returns the result of `render(...)`.

The contact form (`kontakt`) works in two steps:

- **GET** — the page was simply opened → show an empty form.
- **POST** — the form was submitted → `form.is_valid()` checks the data:
  - valid → `form.save()` stores it, `messages.success(...)` and
    `redirect(...)` (so reloading the page does not submit the form again);
  - invalid → the same form is shown again, with errors under the fields.

### 3. Forms — `hallo/forms.py`

`KontaktForm` is a `ModelForm`: it takes its fields, labels and validation from
the `Kontaktanfrage` model. `widgets` add the Tailwind classes to the inputs.

### 4. Models — `hallo/models.py`

Each class is a database table, each attribute a column.

| Model | Table | Stores |
|---|---|---|
| `Notiz` | `hallo_notiz` | notes (title, text, image, date, published flag) |
| `UeberMich` | `hallo_uebermich` | text and image for "Über mich" (single entry) |
| `Seite` | `hallo_seite` | pages created in the admin |
| `Medium` | `hallo_medium` | media library images |
| `Kontaktanfrage` | `hallo_kontaktanfrage` | messages from the contact form |
| `NotFound` | `hallo_notfound` | title and text of the 404 page (single entry) |

Texts are edited in the admin with a rich-text editor (`django-prose-editor`)
and stored as HTML. The editor features are configured once in
`RTE_EXTENSIONS` at the top of `models.py`.

A model field alone does not change what the website shows: for example,
`veroeffentlicht` only hides notes because the views filter on it
(`filter(veroeffentlicht=True)`).

**After every change to `models.py`:**

```bash
ddev exec .venv/bin/python manage.py makemigrations   # create a migration file
ddev exec .venv/bin/python manage.py migrate          # apply it to the database
```

### 5. Templates — `hallo/templates/hallo/`

- `base.html` — the shared layout: `<head>`, menu, messages, footer. Other
  templates start with `{% extends "hallo/base.html" %}` and fill
  `{% block content %}`.
- `_breadcrumbs.html` — a partial (leading `_`), inserted with
  `{% include "hallo/_breadcrumbs.html" with aktuell=... %}`.
- `{{ variable }}` outputs a value, `{% tag %}` is logic (`for`, `if`, `url`).
- `{% csrf_token %}` is required in every form with `method="post"`.
- `|safe` outputs editor HTML as HTML (it was already sanitized when saved).

### 6. Admin — `hallo/admin.py`

Registers the models in `/admin/` and configures the lists: columns, search,
filters and permissions (e.g. "Über mich" cannot be deleted, contact messages
cannot be edited).

## Admin-managed pages (`Seite`)

Create new pages in `/admin/` → **Hallo → Seiten → Seite hinzufügen**.

- **Slug** — part of the URL: `impressum` → `/hallo/seite/impressum/`.
  Filled in from the title while typing; if left empty it is created on save.
- **Veröffentlicht** — off → 404 on the website, the page stays in the admin.
- **Im Menü anzeigen** + **Reihenfolge** — whether and where it appears in the
  menu (lower number = further left).

How it works:

1. **One** view `seite_detail` and **one** template `seite_detail.html` show
   every page — the slug from the URL selects the database row.
2. The menu is built in `base.html` from the variable `menue_seiten`. It is
   available in every template thanks to the **context processor**
   `hallo/context_processors.py` (registered in `config/settings.py` →
   `TEMPLATES`).
3. **Subpages:** pick a parent in "Übergeordnete Seite". The parent gets a
   dropdown (▾) in the menu, and its page and subpages show a sidebar submenu.
   Subpages also show breadcrumbs (Start › Parent › Page). Two levels max.
   `ForeignKey("self")` links to another row of the same table;
   `parent.unterseiten.all()` returns all subpages.
4. `get_absolute_url()` on the model builds the page URL; the admin uses it for
   the "Auf der Website anzeigen" button.

## Media library (`Medium`)

Images live in `/admin/` → **Hallo → Medien** (files in `media/medien/<year>/<month>/`).

Insert an image into a text (notes, "Über mich", pages):

1. Click the image (Figure) button in the editor.
2. Click **Browse…** in the dialog — the media picker opens
   (`/hallo/medien/auswahl/`, admins only).
3. Choose an image (or upload a new one at the top) — URL, alt text and
   caption are filled into the editor dialog.
4. Click **Insert**.

How it works: the editor opens the popup with `?CKEditorFuncNum=<number>`.
Clicking an image runs JavaScript in `medien_auswahl.html` that calls
`window.opener.CKEDITOR.tools.callFunction(number, url, data)` — this is how
the popup sends the result back to the editor.

Note: deleting a medium also removes the image from every text that uses it.

### Image style (CSS class)

Cursor on the image → editor menu **Block style** → "Bild: …"
(Klein, Mittel, Links, Rechts, Rund). The class is set on the `<figure>`.

To add a new style:

1. in `hallo/models.py` → `RTE_EXTENSIONS` → `NodeClass` add
   `{"className": "bild-xyz", "title": "Name"}`;
2. in `hallo/static/hallo/src/input.css` define `& figure.bild-xyz { … }`;
3. rebuild the CSS (`npm run build` or a running `npm run dev`).

A free-text class field would not work: Tailwind only generates classes it
finds in the project files, not in texts stored in the database.

## 404 page (`NotFound`)

Title and text are edited in `/admin/` → **Hallo → Seite nicht gefunden**.

- `config/urls.py` → `handler404 = "hallo.views.notfound"` — Django calls this
  view for every unknown URL and for `get_object_or_404`.
- Only active with **`DEBUG = False`**. With `DEBUG = True` Django shows its
  yellow debug page instead.
- Preview while `DEBUG = True`: `/hallo/404/`.

With `DEBUG = False`, `runserver` no longer serves CSS or uploaded images.
For production this is solved with WhiteNoise (static files) and external
storage (media) — see deployment.

## Tailwind CSS

- Source: `hallo/static/hallo/src/input.css`
- Output: `hallo/static/hallo/tailwind.css` (linked in `base.html`)

```bash
ddev exec npm run dev     # rebuilds the CSS on every save
ddev exec npm run build   # builds once, minified
```

A new Tailwind class in a template only works after the CSS is rebuilt.

## Useful commands

```bash
ddev exec '.venv/bin/pip install -r requirements.txt'   # install Python packages
ddev exec npm install                                   # install Node packages
ddev exec .venv/bin/python manage.py createsuperuser    # create an admin user
ddev exec .venv/bin/python manage.py dbshell            # open the database (SQLite)
```

Run all commands through `ddev exec`: the Python and Node packages are
installed inside the container and do not work directly on the Mac.

## Project structure

```
py_pr/
├── config/            project settings (settings.py, main urls.py)
├── hallo/             the app
│   ├── models.py      database tables
│   ├── views.py       page logic
│   ├── urls.py        URLs
│   ├── forms.py       forms
│   ├── admin.py       admin configuration
│   ├── context_processors.py  variables for every template (menu)
│   ├── migrations/    history of database changes
│   ├── templates/     HTML templates
│   └── static/        CSS
├── media/             uploaded images
├── db.sqlite3         database
├── requirements.txt   Python packages
└── package.json       Node packages and Tailwind commands
```
