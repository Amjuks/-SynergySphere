#!/bin/sh
set -e

# Run migrations
python manage.py makemigrations --noinput
python manage.py migrate --noinput

# Create default superuser if it doesn’t exist
echo "from django.contrib.auth.models import User; \
      User.objects.filter(username='super').exists() or \
      User.objects.create_superuser('super', 'super@example.com', 'user')" \
      | python manage.py shell

exec "$@"
