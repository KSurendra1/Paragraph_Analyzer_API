"""
Paragraph URLs configuration.
"""
from django.urls import path
from . import views

app_name = 'paragraphs'

urlpatterns = [
    path('submit/', views.submit_paragraphs, name='submit'),
    path('search/', views.search_paragraphs, name='search'),
    path('list/', views.list_paragraphs, name='list'),
]