from django.contrib import admin

from .models import CountrySnapshot


@admin.register(CountrySnapshot)
class CountrySnapshotAdmin(admin.ModelAdmin):
	list_display = ('country_code', 'avg_sentiment', 'sentiment_change', 'article_count', 'generated_at')
	list_filter = ('country_code',)
	search_fields = ('country_code',)

# Register your models here.
