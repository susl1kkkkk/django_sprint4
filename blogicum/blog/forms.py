"""Формы приложения blog."""
from django import forms
from django.contrib.auth.forms import UserChangeForm

from .models import Comment, Post, User


class PostForm(forms.ModelForm):
    """Публикация: автор может менять всё, кроме авторства."""

    class Meta:
        model = Post
        exclude = ('author',)
        widgets = {
            'pub_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local'},
            ),
        }


class CommentForm(forms.ModelForm):
    """Текст комментария."""

    class Meta:
        model = Comment
        fields = ('text',)


class ProfileForm(UserChangeForm):
    """Редактирование своего профиля."""

    password = None

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')
