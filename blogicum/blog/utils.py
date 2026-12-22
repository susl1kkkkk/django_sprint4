"""Вспомогательные функции приложения blog."""
from django.core.paginator import Paginator
from django.db.models import Count
from django.utils import timezone

from core.constants import POSTS_BY_PAGE

from .models import Post


def query_posts(posts=Post.objects, only_published=True):
    """Набор публикаций с числом комментариев.

    only_published=False нужен автору, чтобы видеть все свои публикации.
    """
    queryset = posts.select_related('author', 'category', 'location')
    if only_published:
        queryset = queryset.filter(
            is_published=True,
            pub_date__lte=timezone.now(),
            category__is_published=True,
        )
    return queryset.annotate(
        comment_count=Count('comments')
    ).order_by(*Post._meta.ordering)


def get_page(request, posts):
    """Одна страница пагинатора."""
    return Paginator(posts, POSTS_BY_PAGE).get_page(request.GET.get('page'))
