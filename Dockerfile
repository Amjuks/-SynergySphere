# Stage 1: Base
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /code

# Install dependencies
COPY requirements.txt /code/
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Copy project
COPY . /code/

# Collect static files
RUN python manage.py collectstatic --noinput

# Run migrations & create superuser automatically (optional)
CMD python manage.py migrate && \
    python manage.py createsuperuser --noinput --username super --email super@example.com || true && \
    gunicorn synergy_sphere.wsgi:application --bind 0.0.0.0:8000
