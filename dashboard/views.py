from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import CountrySnapshot
from .services.newsdata_client import NewsdataClientError, fetch_country_articles
from .services.text_analytics import average_sentiment, build_word_counts


COUNTRIES = [
	{'code': 'us', 'name': 'United States'},
	{'code': 'cn', 'name': 'China'},
	{'code': 'de', 'name': 'Germany'},
	{'code': 'jp', 'name': 'Japan'},
	{'code': 'in', 'name': 'India'},
	{'code': 'gb', 'name': 'United Kingdom'},
	{'code': 'fr', 'name': 'France'},
	{'code': 'it', 'name': 'Italy'},
	{'code': 'ca', 'name': 'Canada'},
	{'code': 'br', 'name': 'Brazil'},
]

ARTICLES_PER_COUNTRY = 10
WORD_CLOUD_WORDS = 52


def _article_texts(articles):
	texts = []
	for article in articles:
		title = article.get('title') or ''
		description = article.get('description') or ''
		merged = f"{title}. {description}".strip()
		if merged:
			texts.append(merged)
	return texts


def _word_cloud_items(word_counts, max_words=WORD_CLOUD_WORDS):
	if not word_counts:
		return []

	sorted_items = sorted(word_counts.items(), key=lambda item: item[1], reverse=True)[:max_words]
	max_count = sorted_items[0][1]
	min_count = sorted_items[-1][1]
	spread = max(max_count - min_count, 1)

	cloud = []
	for word, count in sorted_items:
		ratio = (count - min_count) / spread
		size_rem = round(0.9 + (ratio * 1.4), 2)
		cloud.append(
			{
				'word': word,
				'count': count,
				'size_rem': size_rem,
			}
		)
	return cloud


def _word_cloud_pairs(word_counts, max_words=WORD_CLOUD_WORDS):
	if not word_counts:
		return []

	sorted_items = sorted(word_counts.items(), key=lambda item: item[1], reverse=True)[:max_words]
	return [[word, count] for word, count in sorted_items]


def _create_country_snapshot(country_code: str, texts):
	avg_sent = average_sentiment(texts)
	previous = CountrySnapshot.objects.filter(country_code=country_code).order_by('-generated_at').first()
	previous_avg = previous.avg_sentiment if previous else 0.0

	return CountrySnapshot.objects.create(
		country_code=country_code,
		avg_sentiment=avg_sent,
		sentiment_change=avg_sent - previous_avg,
		word_counts=build_word_counts(texts, top_n=WORD_CLOUD_WORDS),
		article_count=len(texts),
	)


def world_map(request):
	successful_codes = set()
	failed_countries = []
	all_texts = []

	for country in COUNTRIES:
		try:
			articles = fetch_country_articles(country_code=country['code'], limit=ARTICLES_PER_COUNTRY)
			texts = _article_texts(articles)
			_create_country_snapshot(country['code'], texts)
			successful_codes.add(country['code'])
			all_texts.extend(texts)
		except NewsdataClientError as exc:
			failed_countries.append({'code': country['code'], 'name': country['name'], 'error': str(exc)})

	countries = []
	map_countries = {}
	word_cloud_payload = {'global': {'avg_sentiment': None, 'words': []}, 'countries': {}}

	for country in COUNTRIES:
		snapshot = (
			CountrySnapshot.objects.filter(country_code=country['code'])
			.order_by('-generated_at')
			.first()
		)
		status = 'success' if country['code'] in successful_codes else 'failed'

		country_row = {
			**country,
			'last_updated': snapshot.generated_at if snapshot else None,
			'avg_sentiment': snapshot.avg_sentiment if snapshot else None,
			'sentiment_change': snapshot.sentiment_change if snapshot else None,
			'article_count': snapshot.article_count if snapshot else 0,
			'word_cloud_pairs': _word_cloud_pairs(snapshot.word_counts, max_words=WORD_CLOUD_WORDS) if snapshot else [],
			'dashboard_url': reverse('country_dashboard', kwargs={'country_code': country['code']}),
			'refresh_status': status,
		}
		countries.append(country_row)
		map_countries[country['code'].upper()] = {
			'name': country['name'],
			'url': country_row['dashboard_url'],
			'avg_sentiment': country_row['avg_sentiment'],
			'last_updated': (
				country_row['last_updated'].isoformat() if country_row['last_updated'] else None
			),
			'refresh_status': status,
		}
		word_cloud_payload['countries'][country['code'].upper()] = {
			'avg_sentiment': country_row['avg_sentiment'],
			'words': country_row['word_cloud_pairs'],
		}

	global_avg_sentiment = average_sentiment(all_texts) if all_texts else None
	global_word_cloud = _word_cloud_items(build_word_counts(all_texts, top_n=WORD_CLOUD_WORDS)) if all_texts else []
	global_word_pairs = _word_cloud_pairs(build_word_counts(all_texts, top_n=WORD_CLOUD_WORDS)) if all_texts else []
	word_cloud_payload['global'] = {
		'avg_sentiment': global_avg_sentiment,
		'words': global_word_pairs,
	}

	return render(
		request,
		'dashboard/world_map.html',
		{
			'countries': countries,
			'map_countries': map_countries,
			'global_avg_sentiment': global_avg_sentiment,
			'global_word_cloud': global_word_cloud,
			'word_cloud_payload': word_cloud_payload,
			'articles_per_country': ARTICLES_PER_COUNTRY,
			'load_summary': {
				'attempted': len(COUNTRIES),
				'succeeded': len(successful_codes),
				'failed': len(failed_countries),
				'failed_countries': failed_countries,
			},
		},
	)


def country_dashboard(request, country_code: str):
	country_code = country_code.lower()
	country = next((item for item in COUNTRIES if item['code'] == country_code), None)
	if not country:
		return render(request, 'dashboard/not_found.html', status=404)

	snapshots = CountrySnapshot.objects.filter(country_code=country_code).order_by('-generated_at')
	latest_snapshot = snapshots.first()

	top_words = []
	if latest_snapshot:
		top_words = sorted(
			latest_snapshot.word_counts.items(),
			key=lambda item: item[1],
			reverse=True,
		)[:30]

	context = {
		'country': country,
		'snapshot': latest_snapshot,
		'top_words': top_words,
		'history': list(
			snapshots.values('generated_at', 'avg_sentiment', 'sentiment_change')[:15]
		),
	}
	return render(request, 'dashboard/country_dashboard.html', context)


@require_POST
def refresh_country(request, country_code: str):
	country_code = country_code.lower()
	country = next((item for item in COUNTRIES if item['code'] == country_code), None)
	if not country:
		return render(request, 'dashboard/not_found.html', status=404)

	try:
		articles = fetch_country_articles(country_code=country_code, limit=ARTICLES_PER_COUNTRY)
	except NewsdataClientError as exc:
		messages.error(request, str(exc))
		return redirect('country_dashboard', country_code=country_code)

	texts = _article_texts(articles)
	snapshot = _create_country_snapshot(country_code, texts)

	if snapshot.article_count == 0:
		messages.warning(request, 'No articles were returned for this country in the latest refresh.')
	else:
		messages.success(request, f"Refreshed {snapshot.article_count} articles for {country['name']}.")

	return redirect('country_dashboard', country_code=country_code)
