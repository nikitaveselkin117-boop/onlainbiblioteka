from django.db import models
from django.contrib.auth.models import User


class Book(models.Model):
    GENRE_CHOICES = [
        ('fiction', 'Художественная литература'),
        ('detective', 'Детектив'),
        ('fantasy', 'Фэнтези'),
        ('science', 'Научная литература'),
        ('poetry', 'Поэзия'),
        ('drama', 'Драма'),
        ('other', 'Другое'),
    ]

    title = models.CharField('Название', max_length=50)
    author = models.CharField('Автор', max_length=50)
    year = models.IntegerField('Год издания')
    genre = models.CharField('Жанр', max_length=50, choices=GENRE_CHOICES)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='books')
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} - {self.author}'