# Word Weather

Word Weather is a Django app that pulls country-level news from Newsdata.io and shows:

- latest snapshots per country
- average sentiment and sentiment change
- world-map summary view
- country dashboards with top words

## Tech Stack

- Python 3.11+
- Django 6.0.2
- SQLite (default local DB)
- Newsdata.io API

## Requirements

1. Python 3.11 or newer
2. `pip`
3. A Newsdata.io API key

## Environment Variables

Copy `.env.example` to `.env` and update values:

```env
DJANGO_SECRET_KEY=replace-with-a-long-random-secret
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
NEWSDATA_API_KEY=replace-with-your-newsdata-key
```

Variables used by this project:

- `DJANGO_SECRET_KEY`: Django secret key
- `DJANGO_DEBUG`: `True` or `False`
- `DJANGO_ALLOWED_HOSTS`: Comma-separated hosts
- `NEWSDATA_API_KEY`: Key for Newsdata.io requests

## Local Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create your local env file:

```bash
copy .env.example .env
```

4. Run migrations:

```bash
python manage.py migrate
```

5. Start the server:

```bash
python manage.py runserver
```

6. Open `http://127.0.0.1:8000/`.

## How It Works

- `GET /` refreshes country snapshots and renders the world map dashboard.
- `GET /country/<country_code>/` shows a country dashboard.
- `POST /country/<country_code>/refresh/` manually refreshes one country.

## API Key Privacy

- Real secrets must stay in `.env` only.
- `.env` is git-ignored and should never be committed.
- `.env.example` is safe to commit and share.
- If a key is exposed, rotate it immediately in Newsdata.io.

## Improvement Requests

Improvements are welcome. Please open an issue or PR with:

1. What you want to improve
2. Why it matters (bug, UX, performance, reliability, or security)
3. Proposed approach (optional)
4. Screenshots/logs for context (if applicable)

High-impact ideas:

- add caching/rate-limit awareness for API calls
- improve country coverage and filtering options
- strengthen test coverage for views/services
- add production settings and deployment docs

For contribution workflow and PR expectations, see `CONTRIBUTING.md`.
