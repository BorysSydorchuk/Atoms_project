# brain.com.ua product parser — setup & reproducibility

## Project layout

- `braincomua_project/` — Django project (app: `parser_app`, model: `Product`)
  - `.env.example` — template for the required environment variables (copy to `.env` and fill in)
- `modules/` — parser scripts
  - `load_django.py` — bootstraps Django settings so a plain script can use the ORM
  - `test_1.py` / `test_2.py` — write-then-read smoke test for the DB connection
  - `1_parse_product_bs4.py` — requests + BeautifulSoup, fetches one product URL directly
  - `2_parse_product_selenium.py` — Selenium: homepage → search → first result → scrape
  - `3_parse_product_playwright.py` — Playwright: same flow as above
- `results/` — deliverables: `products_export.csv`, `brain_db_dump.sql`
- `requirements.txt` — pinned Python dependencies

## 1. Prerequisites

- Python 3.12+
- PostgreSQL 17 (server + `psql`/`pg_dump` client tools)
- Google Chrome (used by both Selenium and Playwright's bundled Chromium)

## 2. PostgreSQL setup

Create the database:

```
psql -h localhost -U postgres -c "CREATE DATABASE brain_db;"
```

`braincomua_project/settings.py` reads its secret key and DB connection info from environment
variables (via `python-dotenv`), not from hardcoded values. Copy the template and fill in your
own local values:

```
cd braincomua_project
copy .env.example .env
```

Then edit `.env`:

```
DJANGO_SECRET_KEY=<any random string for local dev>
DB_NAME=brain_db
DB_USER=postgres
DB_PASSWORD=<your local postgres superuser password>
DB_HOST=localhost
DB_PORT=5432
```

`.env` is gitignored — never commit it. `DJANGO_SECRET_KEY`, `DB_NAME`, `DB_USER`, `DB_HOST`, and
`DB_PORT` fall back to dev-friendly defaults if unset; `DB_PASSWORD` has no fallback (it's
`None` if `.env` is missing), so Postgres will refuse the connection until you set it.

## 3. Python environment

```
python -m venv braincomua_env
braincomua_env\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

> **Note:** `modules/load_django.py` hardcodes an absolute path
> (`D:/Python/Atoms/brain/braincomua_project`) so standalone scripts can find the Django
> project. If you clone this repo somewhere else, edit that path in `load_django.py` to match
> your own checkout before running anything in `modules/`.

## 4. Project scaffolding (already done in this repo)

This repo already contains a generated Django project and app, so you don't need to redo this
step — it's documented here so the project can be rebuilt from scratch if needed. From an empty
directory, the project and app were created with:

```
django-admin startproject braincomua_project
cd braincomua_project
python manage.py startapp parser_app
```

`parser_app` was then added to `INSTALLED_APPS` in `settings.py`, `DATABASES` was pointed at
Postgres (see step 2), and the `Product` model was defined in `parser_app/models.py`.

## 5. Django migrations

```
cd braincomua_project
python manage.py migrate
```

This creates all tables, including `parser_app_product`.

## 6. Verify the setup

Before running the real parsers, confirm the ORM can actually reach the database:

```
cd modules
python test_1.py
python test_2.py
```

`test_1.py` writes one throwaway row and prints its `Created` flag and ID. `test_2.py` reads
every row back and prints it. If both scripts run without errors and `test_2.py` lists the row
`test_1.py` just created, the Django ↔ Postgres connection is working end to end.

## 7. Running the parsers

Each script is standalone — run from `modules/`:

```
cd modules
python 1_parse_product_bs4.py
python 2_parse_product_selenium.py
python 3_parse_product_playwright.py
```

Each script:
1. scrapes one product page (bs4 hits a hardcoded URL directly; selenium/playwright drive a
   real browser through the homepage → search button → first result flow),
2. collects all fields into a dict and `pprint`s it,
3. writes the row via `Product.objects.get_or_create(url=..., source=...)` — looked up on
   `(url, source)` together, so re-running the same tool updates its own row instead of
   duplicating it, while a different tool scraping the same URL still gets its own row — then
   sets the remaining scraped fields and saves.

## 8. Exporting results (no custom scripts — use the Postgres client tools)

**CSV export**, via `psql`'s `\copy` (equivalent to pgAdmin's Export Data feature):

```
psql -h localhost -U postgres -d brain_db -c "\copy parser_app_product TO 'results/products_export.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')"
```

Or in pgAdmin: right-click `parser_app_product` → **Import/Export Data...** → Export → format
CSV, header on → save to `results/products_export.csv`.

**Full database dump**, via `pg_dump` (equivalent to pgAdmin's Backup feature):

```
pg_dump -h localhost -U postgres -d brain_db -f results/brain_db_dump.sql
```

Or in pgAdmin: right-click the `brain_db` database → **Backup...** → plain format → save to
`results/brain_db_dump.sql`.

To restore the dump into a fresh database:

```
psql -h localhost -U postgres -d brain_db -f results/brain_db_dump.sql
```
