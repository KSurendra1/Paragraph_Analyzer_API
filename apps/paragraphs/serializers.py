"""
Paragraph serializers.
"""
from rest_framework import serializers
from .models import Paragraph, WordFrequency, ParagraphWordFrequency


class ParagraphSubmissionSerializer(serializers.Serializer):
    """
    Serializer for paragraph submission.
    
    Handles the submission of multiple paragraphs separated by double newlines.
    """
    
    content = serializers.CharField(
        help_text='Paragraphs separated by double newlines (\\n\\n)',
        style={'base_template': 'textarea.html'}
    )
    
    def validate_content(self, value):
        """Validate paragraph content."""
        if not value or not value.strip():
            raise serializers.ValidationError('Content cannot be empty.')
        
        # Split by double newlines and filter out empty paragraphs
        paragraphs = [p.strip() for p in value.split('\n\n') if p.strip()]
        
        if not paragraphs:
            raise serializers.ValidationError('No valid paragraphs found.')
        
        if len(paragraphs) > 50:  # Reasonable limit
            raise serializers.ValidationError('Too many paragraphs. Maximum 50 allowed.')
        
        return value


class ParagraphSerializer(serializers.ModelSerializer):
    """
    Serializer for paragraph data.
    
    Used for retrieving paragraph information.
    """
    
    user_name = serializers.CharField(source='user.name', read_only=True)
    
    class Meta:
        model = Paragraph
        fields = (
            'id',
            'content',
            'word_count',
            'processed',
            'created_at',
            'updated_at',
            'user_name'
        )
        read_only_fields = ('id', 'word_count', 'processed', 'created_at', 'updated_at')


class WordFrequencySerializer(serializers.ModelSerializer):
    """
    Serializer for word frequency data.
    """
    
    class Meta:
        model = WordFrequency
        fields = (
            'word',
            'frequency',
            'updated_at'
        )


class ParagraphSearchResultSerializer(serializers.ModelSerializer):
    """
    Serializer for paragraph search results.
    
    Includes word frequency information for search results.
    """
    
    word_frequency_in_paragraph = serializers.SerializerMethodField()
    
    class Meta:
        model = Paragraph
        fields = (
            'id',
            'content',
            'word_count',
            'created_at',
            'word_frequency_in_paragraph'
        )
    
    def get_word_frequency_in_paragraph(self, obj):
        """Get the frequency of the searched word in this paragraph."""
        search_word = self.context.get('search_word')
        if not search_word:
            return 0
        
        try:
            word_freq = obj.word_frequencies.get(word=search_word.lower())
            return word_freq.frequency
        except ParagraphWordFrequency.DoesNotExist:
            return 0