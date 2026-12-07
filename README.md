# FoodFind – Campus Food-Finding and Budget Guide

Full-stack Django (templates) with PostgreSQL (Supabase).
Course: IM2 – Project Development 2 · Student: Jhush D. Llorando · CIT-U

## Deployment
**Live site:** https://foodfind-llorando-jhush-g08.onrender.com/

### Test accounts (test passwords only)
| Role | Username | Password |
|---|---|---|
| Admin | admin | admin |
| Student | student1 | samplestudent123 |

### Deployment steps (Render + Supabase)
1. Push the code to `main` on GitHub.
2. On Render: New, then Web Service, connect this repository, branch `main`.
3. Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
4. Start command: `gunicorn config.wsgi:application`
5. Add environment variables: `PYTHON_VERSION`, `DEBUG=False`, `SECRET_KEY`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_SSLMODE=require`, `ALLOWED_HOSTS`.
6. Set the Health Check Path to `/login/`, then deploy.
7. Render adds the site's own host to `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` automatically. WhiteNoise serves the static files.

The free instance sleeps when unused, so the first load may take about a minute.

## Core feature: Food Directory with Budget Guide
Admins build the food directory; students browse it and find meals that fit their budget.

| Role | What they can do |
|---|---|
| **Admin** | Add / edit / delete **establishments** and **food items** (price, category, availability); manage **categories**; **verify** establishments before students can see them. |
| **Student** | Browse and search food (keyword, category, max price) with pagination; use the **Budget Guide** (enter a budget, see affordable meals); view verified establishments; **save favorites**; keep and delete their own **search history**. |

Rules enforced: login required everywhere; only admins can create, update or delete directory data (others get 403);
students only see verified, active establishments and available food; favorites and search history belong to the
logged-in user and can only be viewed or changed by that user; price must be greater than 0; duplicate names are
rejected; records still in use cannot be deleted (a friendly error is shown).

### Data model (follows the SDD ERD)
`User 1—N Establishment (created_by, verified_by)` · `Category 1—N FoodItem` · `Establishment 1—N FoodItem` ·
`User 1—N FoodItem (created_by)` · `User 1—N Favorite` (food or establishment) · `User 1—N SearchHistory`.

Apps: `accounts` (PD1: register, login/logout, role dashboards, profile) · `establishments` · `foods` · `favorites`.

## Setup
```bash
python -m venv venv
venv\Scripts\activate          # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # Mac/Linux: cp .env.example .env  -> fill in your Supabase values
python manage.py migrate
python manage.py createsuperuser   # this account gets the Admin role
python manage.py runserver