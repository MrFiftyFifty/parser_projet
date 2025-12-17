from rest_framework import serializers
from parser_app.models import Article, ParseTask


class ParseTaskSerializer(serializers.ModelSerializer):
    articles_count = serializers.IntegerField(source='articles.count', read_only=True)
    
    class Meta:
        model = ParseTask
        fields = [
            'id',
            'name',
            'source_url',
            'is_active',
            'max_pages',
            'request_delay',
            'last_run',
            'created_at',
            'updated_at',
            'articles_count',
        ]
        read_only_fields = ['last_run', 'created_at', 'updated_at']


class ArticleSerializer(serializers.ModelSerializer):
    parse_task_name = serializers.CharField(source='parse_task.name', read_only=True)
    
    class Meta:
        model = Article
        fields = [
            'id',
            'title',
            'url',
            'rank',
            'points',
            'author',
            'comments_count',
            'parsed_at',
            'parse_task',
            'parse_task_name',
        ]
        read_only_fields = ['parsed_at']


class ArticleDetailSerializer(ArticleSerializer):
    parse_task = ParseTaskSerializer(read_only=True)
    
    class Meta(ArticleSerializer.Meta):
        fields = ArticleSerializer.Meta.fields
