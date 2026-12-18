#!/usr/bin/env bash
# Render build step: install dependencies, collect static files, apply migrations.

# Stop on the first failing command
set -o errexit

pip install -r requirements.txt

# Tailwind source folder is skipped; only the built tailwind.css is published.
python manage.py collectstatic --no-input --ignore src
python manage.py migrate
