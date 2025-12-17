from django.urls import path, include
from rest_framework.routers import DefaultRouter

from parser_app.views import (
    ParseTaskViewSet,
    ArticleViewSet,
    article_list_view,
    article_detail_view
)

router = DefaultRouter()
router.register(r'parse-tasks', ParseTaskViewSet, basename='parsetask')
router.register(r'articles', ArticleViewSet, basename='article')

app_name = 'parser_app'

urlpatterns = [
    path('api/', include(router.urls)),
    path('', article_list_view, name='article_list'),
    path('article/<int:pk>/', article_detail_view, name='article_detail'),
]
