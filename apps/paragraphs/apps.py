"""
Paragraphs app configuration.
"""
from django.apps import AppConfig


class ParagraphsConfig(AppConfig):
    """Configuration for Paragraphs app."""
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.paragraphs'
    verbose_name = 'Paragraphs'