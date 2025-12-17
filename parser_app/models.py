from django.db import models
from django.utils import timezone


class ParseTask(models.Model):
    """Model for storing parser configuration and tasks."""
    
    name = models.CharField(max_length=200, unique=True)
    source_url = models.URLField(default='https://news.ycombinator.com/')
    is_active = models.BooleanField(default=True)
    max_pages = models.IntegerField(default=1, help_text='Maximum pages to parse')
    request_delay = models.FloatField(
        default=2.0,
        help_text='Delay between requests in seconds'
    )
    last_run = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Parse Task'
        verbose_name_plural = 'Parse Tasks'
    
    def __str__(self) -> str:
        return f"{self.name} - {'Active' if self.is_active else 'Inactive'}"
    
    def mark_as_run(self) -> None:
        """Mark this task as recently executed."""
        self.last_run = timezone.now()
        self.save(update_fields=['last_run'])


class Article(models.Model):
    """Model for storing parsed news articles."""
    
    parse_task = models.ForeignKey(
        ParseTask,
        on_delete=models.CASCADE,
        related_name='articles'
    )
    title = models.CharField(max_length=500)
    url = models.URLField(max_length=1000, unique=True)
    points = models.IntegerField(null=True, blank=True)
    author = models.CharField(max_length=200, null=True, blank=True)
    comments_count = models.IntegerField(default=0)
    rank = models.IntegerField(null=True, blank=True)
    parsed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-parsed_at', 'rank']
        verbose_name = 'Article'
        verbose_name_plural = 'Articles'
        indexes = [
            models.Index(fields=['-parsed_at']),
            models.Index(fields=['author']),
        ]
    
    def __str__(self) -> str:
        return f"[{self.rank or 'N/A'}] {self.title[:50]}"
