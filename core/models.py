from django.db import models

class AuditSession(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    archive_file = models.FileField(upload_to='archives/')
    criteria = models.JSONField()
    username = models.CharField(max_length=50)

    def __str__(self):
        return f"Audit Session {self.pk} - {self.created_at.date()}"

class FlaggedTweet(models.Model):
    session = models.ForeignKey(AuditSession, on_delete=models.CASCADE, related_name='flagged_tweets')
    tweet_id = models.CharField(max_length=50)
    tweet_text = models.TextField()
    tweet_url = models.URLField()
    deleted = models.BooleanField(default=False)
    reason = models.TextField(blank=True)

    def __str__(self):
        return f"Flagged Tweet {self.tweet_id}"