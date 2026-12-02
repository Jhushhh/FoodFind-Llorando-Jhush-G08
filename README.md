# FoodFind – Campus Food-Finding and Budget Guide

Full-stack Django (templates) with PostgreSQL (Supabase).
Course: IM2 – Project Development 2 · Student: Jhush D. Llorando · CIT-U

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
```
Open http://127.0.0.1:8000/ . Students register at `/register/`.

## Main pages
| URL | Who |
|---|---|
| /register/, /login/, /dashboard/, /profile/ | PD1 account features |
| /foods/, /foods/budget/, /foods/history/ | logged-in users (history: student only) |
| /favorites/ | student only |
| /establishments/ | logged-in users (students see verified only) |
| /establishments/add/, /foods/manage/, /categories/ | admin only |

## Running the tests
```bash
python manage.py test
```
This runs the automated tests for accounts, establishments, foods and favorites. Run one app only with `python manage.py test foods`.

## Git workflow
`main` (stable, changes by pull request only) ← `develop` ← `feature/*` branches, each merged by pull request.