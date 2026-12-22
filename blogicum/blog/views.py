"""View-функции приложения blog."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Post, User
from .utils import get_page, query_posts


def get_visible_post(request, post_id):
    """Пост, доступный посетителю: автору — любой свой."""
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        post = get_object_or_404(query_posts(), id=post_id)
    return post


def index(request):
    """Главная страница."""
    context = {'page_obj': get_page(request, query_posts())}
    return render(request, 'blog/index.html', context)


def category_posts(request, category_slug):
    """Публикации категории."""
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    context = {
        'category': category,
        'page_obj': get_page(request, query_posts(category.posts)),
    }
    return render(request, 'blog/category.html', context)


def profile(request, username):
    """Страница пользователя."""
    author = get_object_or_404(User, username=username)
    posts = query_posts(author.posts, only_published=author != request.user)
    context = {'profile': author, 'page_obj': get_page(request, posts)}
    return render(request, 'blog/profile.html', context)


@login_required
def edit_profile(request):
    """Редактирование своего профиля."""
    form = ProfileForm(request.POST or None, instance=request.user)
    if not form.is_valid():
        return render(request, 'blog/user.html', {'form': form})
    form.save()
    return redirect('blog:profile', form.instance.username)


def post_detail(request, post_id):
    """Страница публикации с комментариями."""
    post = get_visible_post(request, post_id)
    context = {
        'post': post,
        'form': CommentForm(),
        'comments': post.comments.select_related('author'),
    }
    return render(request, 'blog/detail.html', context)


@login_required
def create_post(request):
    """Новая публикация."""
    form = PostForm(request.POST or None, files=request.FILES or None)
    if not form.is_valid():
        return render(request, 'blog/create.html', {'form': form})
    post = form.save(commit=False)
    post.author = request.user
    post.save()
    return redirect('blog:profile', request.user.username)


@login_required
def edit_post(request, post_id):
    """Редактирование публикации автором."""
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id)
    form = PostForm(
        request.POST or None, files=request.FILES or None, instance=post
    )
    if not form.is_valid():
        return render(request, 'blog/create.html', {'form': form})
    form.save()
    return redirect('blog:post_detail', post_id)


@login_required
def delete_post(request, post_id):
    """Удаление публикации с подтверждением."""
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id)
    if request.method != 'POST':
        context = {'form': PostForm(instance=post)}
        return render(request, 'blog/create.html', context)
    post.delete()
    return redirect('blog:profile', request.user.username)


@login_required
def add_comment(request, post_id):
    """Новый комментарий."""
    post = get_visible_post(request, post_id)
    form = CommentForm(request.POST or None)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
    return redirect('blog:post_detail', post_id)


@login_required
def edit_comment(request, post_id, comment_id):
    """Редактирование своего комментария."""
    post = get_object_or_404(Post, id=post_id)
    comment = get_object_or_404(post.comments, id=comment_id)
    if comment.author != request.user:
        return redirect('blog:post_detail', post_id)
    form = CommentForm(request.POST or None, instance=comment)
    if not form.is_valid():
        context = {'form': form, 'comment': comment}
        return render(request, 'blog/comment.html', context)
    form.save()
    return redirect('blog:post_detail', post_id)


@login_required
def delete_comment(request, post_id, comment_id):
    """Удаление своего комментария с подтверждением."""
    post = get_object_or_404(Post, id=post_id)
    comment = get_object_or_404(post.comments, id=comment_id)
    if comment.author != request.user:
        return redirect('blog:post_detail', post_id)
    if request.method != 'POST':
        return render(request, 'blog/comment.html', {'comment': comment})
    comment.delete()
    return redirect('blog:post_detail', post_id)
