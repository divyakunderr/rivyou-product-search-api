# Rivyou Product Search API

Django REST Framework backend for the Rivyou internship assignment. It provides JWT authentication, protected product endpoints, CSV import, and a relevance-ranked product search API that prioritizes true category matches above marketing tag matches.

## Features

- JWT register, login, and logout with 7-day access tokens.
- Logout invalidates the presented access token through a server-side denylist.
- Protected product search endpoint with category-first ranking.
- Product detail, category listing, and admin-only product creation.
- CSV import management command for `products_data.csv`.
- Swagger UI at `/api/docs/`.
- Focused tests for ranking logic and API behavior.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py import_products data/products_data.csv --clear
python manage.py runserver
```

SQLite is used by default so reviewers can run the project quickly. To use PostgreSQL, set the variables from `.env.example` before running migrations.

## API

### Auth

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/logout`

Use protected endpoints with:

```http
Authorization: Bearer <token>
```

### Products

- `GET /api/products/search?q=<query>&limit=20&offset=0`
- `GET /api/products/search?q=<query>&category_filter=Smartphones`
- `GET /api/products/<id>`
- `GET /api/products/category/<category>`
- `POST /api/products` admin only

## Ranking Logic

Search results are ranked in three tiers:

1. Category matches, such as `smartphone` matching `Smartphones`.
2. Tag matches where category does not match, such as chargers tagged `smartphone`.
3. Product name or description matches.

Within tiers, products are sorted by score, exact tag matches, total tag matches, then id. Search is case-insensitive, supports partial matches like `phone` to `smartphone`, and includes fuzzy tag matching for simple typos.

Example:

```bash
curl -H "Authorization: Bearer <token>" \
  "http://127.0.0.1:8000/api/products/search?q=smartphone&limit=20"
```

## Tests

```bash
coverage run manage.py test
coverage report
```
