# Maison Nuitea - Gestion de stock

Application Django mobile-first pour gérer les produits, variantes, stocks et ventes manuelles.

## Installation locale

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py seed_defaults
python manage.py createsuperuser
python manage.py runserver
```

Ouvrir http://127.0.0.1:8000

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

## Tests

```powershell
python manage.py test
```

## Déploiement Render

1. Connecter le dépôt GitHub à Render.
2. Créer un service Web depuis le Dockerfile.
3. Ajouter une base PostgreSQL Render.
4. Configurer les variables d'environnement `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS` et `DATABASE_URL`.
5. Définir la commande de démarrage : `gunicorn config.wsgi:application --bind 0.0.0.0:10000`.
6. Exécuter `python manage.py migrate && python manage.py seed_defaults` dans le shell Render.
7. Créer l'administrateur avec `python manage.py createsuperuser`.

## Sauvegarde PostgreSQL

Sauvegarde : `pg_dump "$DATABASE_URL" > sauvegarde.sql`

Restauration : `psql "$DATABASE_URL" < sauvegarde.sql`
