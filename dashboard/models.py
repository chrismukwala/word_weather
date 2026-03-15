from django.db import models


class CountrySnapshot(models.Model):
	country_code = models.CharField(max_length=8, db_index=True)
	avg_sentiment = models.FloatField(default=0.0)
	sentiment_change = models.FloatField(default=0.0)
	word_counts = models.JSONField(default=dict)
	article_count = models.PositiveIntegerField(default=0)
	generated_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['-generated_at']

	def __str__(self):
		return f"{self.country_code.upper()} @ {self.generated_at:%Y-%m-%d %H:%M}"
