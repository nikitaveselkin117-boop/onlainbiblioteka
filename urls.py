from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('books/', views.book_list, name='book_list'),
    path('books/add/', views.book_add, name='book_add'),
    path('books/search/', views.book_search, name='book_search'),
    path('books/delete/', views.book_delete, name='book_delete'),
    path('books/download/<int:book_id>/', views.book_download, name='book_download'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
]