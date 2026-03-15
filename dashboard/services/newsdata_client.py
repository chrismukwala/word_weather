import requests
from django.conf import settings


class NewsdataClientError(Exception):
    pass


def fetch_country_articles(country_code: str, limit: int = 25):
    if not settings.NEWSDATA_API_KEY:
        raise NewsdataClientError('Missing NEWSDATA_API_KEY in environment.')

    try:
        requested_limit = int(limit)
    except (TypeError, ValueError):
        requested_limit = 10

    safe_limit = max(1, min(requested_limit, 10))

    response = requests.get(
        'https://newsdata.io/api/1/latest',
        params={
            'apikey': settings.NEWSDATA_API_KEY,
            'country': country_code.lower(),
            'language': 'en',
            'size': safe_limit,
        },
        timeout=20,
    )

    if response.status_code != 200:
        message = None
        try:
            payload = response.json()
            results = payload.get('results')
            if isinstance(results, dict):
                message = results.get('message')
        except ValueError:
            message = None

        if message:
            raise NewsdataClientError(f'Newsdata API request failed ({response.status_code}): {message}')

        raise NewsdataClientError(f'Newsdata API request failed ({response.status_code}).')

    payload = response.json()
    results = payload.get('results', [])
    return results if isinstance(results, list) else []
