from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Book


class RegisterForm(UserCreationForm):


    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('Пользователь с таким логином уже существует')
        return username


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'year', 'genre']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название'}),
            'author': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите автора'}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Год издания'}),
            'genre': forms.Select(attrs={'class': 'form-control'}),
        }


class SearchForm(forms.Form):
    title = forms.CharField(
        required=False,
        label='Название',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Частичное совпадение'})
    )
    author = forms.CharField(
        required=False,
        label='Автор',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Частичное совпадение'})
    )
    year_from = forms.IntegerField(
        required=False,
        label='Год от',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Начиная с'})
    )
    year_to = forms.IntegerField(
        required=False,
        label='Год до',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Заканчивая'})
    )


class DeleteForm(forms.Form):
    DELETE_CHOICES = [
        ('id', 'По ID'),
        ('title', 'По названию'),
    ]
    delete_by = forms.ChoiceField(
        choices=DELETE_CHOICES,
        widget=forms.RadioSelect,
        label='Способ удаления'
    )
    book_id = forms.IntegerField(
        required=False,
        label='ID книги',
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    book_title = forms.CharField(
        required=False,
        label='Название книги',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    def clean(self):
        cleaned_data = super().clean()
        delete_by = cleaned_data.get('delete_by')
        book_id = cleaned_data.get('book_id')
        book_title = cleaned_data.get('book_title')

        if delete_by == 'id' and not book_id:
            raise forms.ValidationError('Введите ID книги')
        if delete_by == 'title' and not book_title:
            raise forms.ValidationError('Введите название книги')
        return cleaned_data