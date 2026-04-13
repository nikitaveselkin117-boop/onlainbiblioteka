from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse
from .models import Book
from .forms import RegisterForm, BookForm, SearchForm, DeleteForm
import json


def register(request):
    if request.user.is_authenticated:
        return redirect('home')


    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация успешно завершена!')
            return redirect('home')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = RegisterForm()

    return render(request, 'books/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Добро пожаловать, {username}!')
            return redirect('home')
        else:
            messages.error(request, 'Неверное имя пользователя или пароль')

    return render(request, 'books/login.html')


def user_logout(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы')
    return redirect('login')


@login_required
def home(request):
    book_count = Book.objects.filter(user=request.user).count()
    return render(request, 'books/home.html', {'book_count': book_count})


@login_required
def book_list(request):
    books = Book.objects.filter(user=request.user)
    return render(request, 'books/book_list.html', {'books': books})


@login_required
def book_add(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.user = request.user
            book.save()
            messages.success(request, f'Книга "{book.title}" успешно добавлена!')
            return redirect('book_list')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме')
    else:
        form = BookForm()

    return render(request, 'books/book_add.html', {'form': form})


@login_required
def book_search(request):
    books = None
    form = SearchForm(request.GET or None)

    if request.method == 'GET' and form.is_valid():
        title = form.cleaned_data.get('title')
        author = form.cleaned_data.get('author')
        year_from = form.cleaned_data.get('year_from')
        year_to = form.cleaned_data.get('year_to')

        query = Q(user=request.user)

        if title:
            query &= Q(title__icontains=title)
        if author:
            query &= Q(author__icontains=author)
        if year_from:
            query &= Q(year__gte=year_from)
        if year_to:
            query &= Q(year__lte=year_to)

        books = Book.objects.filter(query)

        if not books.exists():
            messages.info(request, 'Книги не найдены')

    return render(request, 'books/book_search.html', {'form': form, 'books': books})


@login_required
def book_delete(request):
    if request.method == 'POST':
        form = DeleteForm(request.POST)
        if form.is_valid():
            delete_by = form.cleaned_data['delete_by']
            book = None

            if delete_by == 'id':
                book_id = form.cleaned_data['book_id']
                try:
                    book = Book.objects.get(id=book_id, user=request.user)
                except Book.DoesNotExist:
                    messages.error(request, f'Книга с ID {book_id} не найдена')
            else:
                book_title = form.cleaned_data['book_title']
                books = Book.objects.filter(title__iexact=book_title, user=request.user)
                if books.count() == 1:
                    book = books.first()
                elif books.count() > 1:
                    messages.error(request,
                                   f'Найдено несколько книг с названием "{book_title}". Используйте удаление по ID')
                    return render(request, 'books/book_delete.html', {'form': form})
                else:
                    messages.error(request, f'Книга "{book_title}" не найдена')

            if book:
                book_title = book.title
                book.delete()
                messages.success(request, f'Книга "{book_title}" успешно удалена')
                return redirect('book_list')
    else:
        form = DeleteForm()

    return render(request, 'books/book_delete.html', {'form': form})


@login_required
def book_download(request, book_id):
    book = get_object_or_404(Book, id=book_id, user=request.user)
    content = f"""Название: {book.title}
Автор: {book.author}
Год издания: {book.year}
Жанр: {dict(Book.GENRE_CHOICES).get(book.genre, book.genre)}
Добавлена: {book.created_at.strftime('%d.%m.%Y %H:%M')}
"""

    response = HttpResponse(content, content_type='text/plain')
    response['Content-Disposition'] = f'attachment; filename="book_{book.id}_{book.title}.txt"'

    messages.success(request, f'Начинается скачивание книги "{book.title}"')
    return response
