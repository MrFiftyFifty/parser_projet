from django.shortcuts import render, get_object_or_404
from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend

from parser_app.models import Article, ParseTask
from parser_app.serializers import (
    ArticleSerializer,
    ArticleDetailSerializer,
    ParseTaskSerializer
)


class ParseTaskViewSet(viewsets.ModelViewSet):
    """
    ViewSet for ParseTask model.
    
    Provides CRUD operations for parse tasks.
    """
    queryset = ParseTask.objects.all()
    serializer_class = ParseTaskSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['name', 'source_url']
    ordering_fields = ['created_at', 'last_run', 'name']
    ordering = ['-created_at']


class ArticleViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Article model.
    
    Provides read-only operations for articles.
    Supports filtering by parse_task, author, date range.
    """
    queryset = Article.objects.select_related('parse_task').all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['parse_task', 'author']
    search_fields = ['title', 'author']
    ordering_fields = ['parsed_at', 'rank', 'points', 'comments_count']
    ordering = ['-parsed_at']
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ArticleDetailSerializer
        return ArticleSerializer


def article_list_view(request):
    """Display list of latest articles."""
    articles = Article.objects.select_related('parse_task').all()[:10]
    return render(request, 'parser_app/article_list.html', {'articles': articles})


def article_detail_view(request, pk):
    """Display article details."""
    article = get_object_or_404(Article.objects.select_related('parse_task'), pk=pk)
    return render(request, 'parser_app/article_detail.html', {'article': article})
