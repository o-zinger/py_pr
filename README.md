# Мои заметки — сайт на Django

Учебный проект: заметки с картинками, страница «Über mich» и контактная форма.
Всё запускается внутри DDEV.

## Запуск

```bash
ddev start                                                    # запустить контейнер
ddev exec .venv/bin/python manage.py runserver 0.0.0.0:8000   # окно 1: Django
ddev exec npm run dev                                         # окно 2: Tailwind (watch)
```

Сайт: `/hallo/`, админка: `/admin/`.

## Как это устроено (путь запроса)

Когда браузер открывает страницу, запрос проходит через несколько файлов по очереди:

```
Браузер → /hallo/kontakt/
   → config/urls.py      "hallo/..." передаётся в приложение hallo
   → hallo/urls.py       находит адрес "kontakt/" и вызывает функцию kontakt
   → hallo/views.py      решает, что делать (показать форму или обработать её)
   → hallo/forms.py      описывает поля формы и проверяет данные
   → hallo/models.py     описывает таблицы в базе данных
   → templates/…html     выводит HTML-страницу
Браузер ← готовый HTML
```

### 1. URL — какой адрес какую функцию вызывает

- `config/urls.py` — главный файл адресов. Строка `path("hallo/", include("hallo.urls"))`
  передаёт всё, что начинается с `/hallo/`, в приложение `hallo`.
- `hallo/urls.py` — адреса приложения:

| Адрес | Функция во `views.py` | Имя (для `{% url %}`) |
|---|---|---|
| `/hallo/` | `startseite` | `startseite` |
| `/hallo/notiz/<id>/` | `notiz_detail` | `notiz_detail` |
| `/hallo/about/` | `about` | `about` |
| `/hallo/kontakt/` | `kontakt` | `kontakt` |
| `/hallo/seite/<slug>/` | `seite_detail` | `seite_detail` |

В шаблонах ссылки пишутся через имя, а не через адрес: `{% url 'kontakt' %}`.
Если адрес потом изменится, ссылки обновятся сами.

### 2. View — что происходит

Функция во `views.py` получает запрос (`request`) и возвращает страницу.
Обычно она:

1. берёт данные из базы (`Notiz.objects.order_by(...)`),
2. передаёт их в шаблон через словарь (`{"notizen": notizen}`),
3. возвращает результат `render(...)`.

Форма (`kontakt`) работает в два шага:

- **GET** — страницу просто открыли → показать пустую форму.
- **POST** — форму отправили → `form.is_valid()` проверяет данные:
  - всё правильно → `form.save()` сохраняет в базу, `messages.success(...)`
    и `redirect(...)` (чтобы при обновлении страницы форма не ушла второй раз);
  - есть ошибки → та же форма показывается снова, с ошибками под полями.

### 3. Форма — `hallo/forms.py`

`KontaktForm` — это `ModelForm`: поля, подписи и проверки она берёт из модели
`Kontaktanfrage`. Через `widgets` к полям добавляются классы Tailwind.

### 4. Модель — `hallo/models.py`

Каждый класс — это таблица в базе, каждый атрибут — колонка.

| Модель | Таблица | Что хранит |
|---|---|---|
| `Notiz` | `hallo_notiz` | заметки (заголовок, текст, картинка, дата) |
| `UeberMich` | `hallo_uebermich` | текст и картинка для «Über mich» (одна запись) |
| `Kontaktanfrage` | `hallo_kontaktanfrage` | сообщения из контактной формы |
| `Seite` | `hallo_seite` | страницы, созданные в админке |

Текст заметок и «Über mich» редактируется в админке через Rich-Text-Editor
(`django-prose-editor`) и хранится как HTML.

**После каждого изменения в `models.py`:**

```bash
ddev exec .venv/bin/python manage.py makemigrations   # создать файл миграции
ddev exec .venv/bin/python manage.py migrate          # применить к базе
```

### 5. Шаблон — `hallo/templates/hallo/`

- `base.html` — общий каркас: `<head>`, меню, сообщения. Остальные шаблоны
  начинаются с `{% extends "hallo/base.html" %}` и заполняют `{% block content %}`.
- `{{ переменная }}` — вывести значение, `{% тег %}` — логика (`for`, `if`, `url`).
- `{% csrf_token %}` обязателен в каждой форме с `method="post"`.
- `|safe` выводит HTML из редактора как HTML (текст уже очищен при сохранении).

### 6. Админка — `hallo/admin.py`

Регистрирует модели в `/admin/` и настраивает списки: колонки, поиск, фильтры,
права (например, «Über mich» нельзя удалить, сообщения нельзя изменить).

## Страницы из админки (`Seite`)

Новые страницы создаются в `/admin/` → **Hallo → Seiten → Seite hinzufügen**.

- **Slug** — часть адреса: `impressum` → `/hallo/seite/impressum/`.
  Заполняется сам из заголовка; если оставить пустым — тоже создастся при сохранении.
- **Veröffentlicht** — выключено → на сайте 404, в админке страница остаётся.
- **Im Menü anzeigen** + **Reihenfolge** — показывать ли в меню и где
  (меньше число — левее).

Как это работает:

1. Все страницы показывает **одна** view `seite_detail` и **один** шаблон
   `seite_detail.html` — по slug из адреса находится нужная запись в базе.
2. Меню строится в `base.html` из переменной `menue_seiten`. Она есть в каждом
   шаблоне благодаря **context processor** `hallo/context_processors.py`
   (подключён в `config/settings.py` → `TEMPLATES`).
3. **Подстраницы:** в поле «Übergeordnete Seite» выбрать родителя. Родитель
   получает в меню выпадающий список (▾), а на его странице и на подстраницах
   слева появляется боковое подменю. Уровней максимум два.
   `ForeignKey("self")` — связь с другой записью той же таблицы;
   `parent.unterseiten.all()` — все подстраницы.
4. `get_absolute_url()` в модели строит адрес страницы; админка использует его
   для кнопки «Auf der Website anzeigen».

## Медиатека (`Medium`)

Картинки хранятся в `/admin/` → **Hallo → Medien** (файлы — в `media/medien/<год>/<месяц>/`).

Вставить картинку в текст (заметки, «Über mich», страницы):

1. В редакторе нажать кнопку картинки (Figure).
2. В окне нажать **Browse…** — откроется окно медиатеки
   (`/hallo/medien/auswahl/`, только для админов).
3. Выбрать картинку (или сначала загрузить новую сверху) — адрес,
   Alt-текст и подпись подставятся в окно редактора.
4. **Insert**.

Как это работает: редактор открывает окно с `?CKEditorFuncNum=<номер>`.
При клике на картинку JavaScript в `medien_auswahl.html` вызывает
`window.opener.CKEDITOR.tools.callFunction(номер, url, данные)` — так окно
передаёт результат обратно в редактор.

Важно: если удалить медиум, картинка исчезнет и из текстов, где она вставлена.

### Стиль картинки (CSS-класс)

Курсор на картинке → в меню редактора **Block style** → «Bild: …»
(Klein, Mittel, Links, Rechts, Rund). Класс ставится на `<figure>`.

Новый стиль добавить так:

1. в `hallo/models.py` → `RTE_EXTENSIONS` → `NodeClass` дописать
   `{"className": "bild-xyz", "title": "Название"}`;
2. в `hallo/static/hallo/src/input.css` описать `& figure.bild-xyz { … }`;
3. пересобрать CSS (`npm run build` или работающий `npm run dev`).

Свободный ввод класса не подходит: Tailwind собирает только классы, которые
есть в файлах проекта, а не в текстах из базы.

## Страница 404 (`NotFound`)

Заголовок и текст редактируются в `/admin/` → **Hallo → Seite nicht gefunden**.

- `config/urls.py` → `handler404 = "hallo.views.notfound"` — Django сам вызывает
  эту view для любого неизвестного адреса и для `get_object_or_404`.
- Работает **только при `DEBUG = False`**. При `DEBUG = True` Django показывает
  свою жёлтую отладочную страницу.
- Посмотреть страницу при `DEBUG = True`: `/hallo/404/`.

## Tailwind CSS

- Исходник: `hallo/static/hallo/src/input.css`
- Результат: `hallo/static/hallo/tailwind.css` (подключён в `base.html`)

```bash
ddev exec npm run dev     # пересобирает CSS при каждом сохранении
ddev exec npm run build   # собрать один раз, сжато
```

Новый класс Tailwind в шаблоне работает только после пересборки CSS.

## Полезные команды

```bash
ddev exec '.venv/bin/pip install -r requirements.txt'   # установить Python-пакеты
ddev exec npm install                                   # установить Node-пакеты
ddev exec .venv/bin/python manage.py createsuperuser    # создать админа
ddev exec .venv/bin/python manage.py dbshell            # открыть базу (SQLite)
```

Все команды запускаются через `ddev exec`: Python- и Node-пакеты установлены
внутри контейнера, на Mac напрямую они не работают.

## Структура проекта

```
py_pr/
├── config/            настройки проекта (settings.py, главный urls.py)
├── hallo/             приложение
│   ├── models.py      таблицы базы
│   ├── views.py       логика страниц
│   ├── urls.py        адреса
│   ├── forms.py       формы
│   ├── admin.py       настройки админки
│   ├── migrations/    история изменений базы
│   ├── templates/     HTML-шаблоны
│   └── static/        CSS
├── media/             загруженные картинки
├── db.sqlite3         база данных
├── requirements.txt   Python-пакеты
└── package.json       Node-пакеты и команды Tailwind
```
