"""
Paragraph models.
"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class Paragraph(models.Model):
    """
    Model representing a paragraph submitted by a user.
    
    Stores paragraph content and metadata for processing
    and search functionality.
    """
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_('Unique identifier for the paragraph')
    )
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='paragraphs',
        help_text=_('User who submitted the paragraph')
    )
    
    content = models.TextField(
        help_text=_('Original paragraph content')
    )
    
    word_count = models.PositiveIntegerField(
        default=0,
        help_text=_('Total number of words in the paragraph')
    )
    
    processed = models.BooleanField(
        default=False,
        help_text=_('Whether the paragraph has been processed for word frequency')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text=_('Timestamp when the paragraph was created')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text=_('Timestamp when the paragraph was last updated')
    )
    
    class Meta:
        """Meta options for Paragraph model."""
        verbose_name = _('Paragraph')
        verbose_name_plural = _('Paragraphs')
        db_table = 'paragraphs'
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['processed']),
            models.Index(fields=['word_count']),
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        """String representation of the paragraph."""
        content_preview = (self.content[:50] + '...') if len(self.content) > 50 else self.content
        return f"Paragraph by {self.user.name}: {content_preview}"


class WordFrequency(models.Model):
    """
    Model for tracking word frequency per user.
    
    Stores the frequency of each word for each user,
    enabling efficient search functionality.
    """
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_('Unique identifier for the word frequency record')
    )
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='word_frequencies',
        help_text=_('User associated with this word frequency')
    )
    
    word = models.CharField(
        max_length=100,
        help_text=_('The word (lowercase)')
    )
    
    frequency = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of times this word appears across user\'s paragraphs')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text=_('Timestamp when the record was created')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text=_('Timestamp when the record was last updated')
    )
    
    class Meta:
        """Meta options for WordFrequency model."""
        verbose_name = _('Word Frequency')
        verbose_name_plural = _('Word Frequencies')
        db_table = 'word_frequencies'
        unique_together = [['user', 'word']]
        indexes = [
            models.Index(fields=['user', 'word']),
            models.Index(fields=['user', 'frequency']),
            models.Index(fields=['word']),
        ]
        ordering = ['-frequency']
    
    def __str__(self):
        """String representation of the word frequency."""
        return f"{self.user.name}: '{self.word}' ({self.frequency})"


class ParagraphWordFrequency(models.Model):
    """
    Model for tracking word frequency within individual paragraphs.
    
    Links paragraphs to their word frequencies for search functionality.
    """
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_('Unique identifier for the paragraph word frequency record')
    )
    
    paragraph = models.ForeignKey(
        Paragraph,
        on_delete=models.CASCADE,
        related_name='word_frequencies',
        help_text=_('Paragraph containing this word')
    )
    
    word = models.CharField(
        max_length=100,
        help_text=_('The word (lowercase)')
    )
    
    frequency = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of times this word appears in this paragraph')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text=_('Timestamp when the record was created')
    )
    
    class Meta:
        """Meta options for ParagraphWordFrequency model."""
        verbose_name = _('Paragraph Word Frequency')
        verbose_name_plural = _('Paragraph Word Frequencies')
        db_table = 'paragraph_word_frequencies'
        unique_together = [['paragraph', 'word']]
        indexes = [
            models.Index(fields=['paragraph', 'word']),
            models.Index(fields=['word', 'frequency']),
            models.Index(fields=['paragraph', 'frequency']),
        ]
        ordering = ['-frequency']
    
    def __str__(self):
        """String representation of the paragraph word frequency."""
        return f"{self.paragraph.id}: '{self.word}' ({self.frequency})"