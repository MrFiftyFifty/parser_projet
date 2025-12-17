from django.contrib import admin
from django.utils.html import format_html

from parser_app.models import ParseTask, Article
from parser_app.services import HackerNewsParser


@admin.register(ParseTask)
class ParseTaskAdmin(admin.ModelAdmin):
    list_display = [
        'name',
        'source_url',
        'is_active',
        'max_pages',
        'request_delay',
        'last_run',
        'articles_count',
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'source_url']
    readonly_fields = ['last_run', 'created_at', 'updated_at']
    actions = ['run_parser_action']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'source_url', 'is_active')
        }),
        ('Configuration', {
            'fields': ('max_pages', 'request_delay')
        }),
        ('Timestamps', {
            'fields': ('last_run', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def articles_count(self, obj):
        count = obj.articles.count()
        return format_html('<strong>{}</strong>', count)
    articles_count.short_description = 'Articles'
    
    @admin.action(description='Run parser for selected tasks')
    def run_parser_action(self, request, queryset):
        success_count = 0
        error_count = 0
        
        for task in queryset:
            try:
                parser = HackerNewsParser(task)
                stats = parser.run()
                
                self.message_user(
                    request,
                    f'✓ {task.name}: Parsed {stats["parsed"]}, Saved {stats["saved"]}'
                )
                success_count += 1
            except Exception as e:
                self.message_user(
                    request,
                    f'✗ Error in {task.name}: {str(e)}',
                    level='error'
                )
                error_count += 1
        
        if success_count:
            self.message_user(
                request,
                f'Successfully ran parser for {success_count} task(s)'
            )
        if error_count:
            self.message_user(
                request,
                f'Failed to run parser for {error_count} task(s)',
                level='warning'
            )


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = [
        'rank',
        'title_short',
        'author',
        'points',
        'comments_count',
        'parsed_at',
        'parse_task',
    ]
    list_filter = ['parse_task', 'parsed_at', 'author']
    search_fields = ['title', 'url', 'author']
    readonly_fields = ['parsed_at']
    date_hierarchy = 'parsed_at'
    
    fieldsets = (
        ('Article Information', {
            'fields': ('title', 'url', 'rank')
        }),
        ('Statistics', {
            'fields': ('points', 'author', 'comments_count')
        }),
        ('Meta', {
            'fields': ('parse_task', 'parsed_at')
        }),
    )
    
    def title_short(self, obj):
        if len(obj.title) > 50:
            return format_html(
                '<span title="{}">{}</span>',
                obj.title,
                obj.title[:47] + '...'
            )
        return obj.title
    title_short.short_description = 'Title'
    
    def has_add_permission(self, request):
        return False
