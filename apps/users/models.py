"""
User models.
"""
import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Custom user model with additional fields.
    
    Extends Django's AbstractUser with additional fields:
    - id: UUID primary key instead of integer
    - name: User's full name
    - date_of_birth: User's date of birth
    - created_at: Timestamp when user was created
    - updated_at: Timestamp when user was last updated
    """
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_('Unique identifier for the user')
    )
    
    name = models.CharField(
        max_length=255,
        help_text=_('User\'s full name')
    )
    
    email = models.EmailField(
        unique=True,
        help_text=_('User\'s email address (must be unique)')
    )
    
    date_of_birth = models.DateField(
        null=True,
        blank=True,
        help_text=_('User\'s date of birth')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text=_('Timestamp when the user was created')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text=_('Timestamp when the user was last updated')
    )
    
    # Use email as username field
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'username']
    
    class Meta:
        """Meta options for User model."""
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        db_table = 'users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        """String representation of the user."""
        return f"{self.name} ({self.email})"
    
    def get_full_name(self):
        """Return the user's full name."""
        return self.name
    
    def get_short_name(self):
        """Return a short name for the user."""
        return self.name.split(' ')[0] if self.name else self.email