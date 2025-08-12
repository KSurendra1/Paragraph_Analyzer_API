"""
Celery tasks for paragraph processing.
"""
import re
from collections import Counter
from celery import shared_task
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from .models import Paragraph, WordFrequency, ParagraphWordFrequency

User = get_user_model()


def tokenize_text(text):
    """
    Tokenize text into words.
    
    Args:
        text (str): Input text to tokenize
        
    Returns:
        list: List of lowercase words
    """
    # Remove punctuation and split by whitespace
    words = re.findall(r'\b\w+\b', text.lower())
    return words


@shared_task(bind=True)
def process_paragraphs(self, paragraph_ids):
    """
    Process paragraphs asynchronously.
    
    Tokenizes words and updates word frequency counters.
    
    Args:
        paragraph_ids (list): List of paragraph IDs to process
        
    Returns:
        dict: Processing results
    """
    try:
        processed_count = 0
        error_count = 0
        
        for paragraph_id in paragraph_ids:
            try:
                paragraph = Paragraph.objects.get(id=paragraph_id)
                
                if paragraph.processed:
                    continue
                
                # Tokenize the paragraph content
                words = tokenize_text(paragraph.content)
                word_counts = Counter(words)
                
                # Update paragraph word count
                paragraph.word_count = len(words)
                
                # Process each unique word in the paragraph
                for word, count in word_counts.items():
                    # Update user's overall word frequency
                    user_word_freq, created = WordFrequency.objects.get_or_create(
                        user=paragraph.user,
                        word=word,
                        defaults={'frequency': 0}
                    )
                    user_word_freq.frequency += count
                    user_word_freq.save()
                    
                    # Create paragraph-specific word frequency
                    ParagraphWordFrequency.objects.create(
                        paragraph=paragraph,
                        word=word,
                        frequency=count
                    )
                
                # Mark paragraph as processed
                paragraph.processed = True
                paragraph.save()
                
                processed_count += 1
                
            except Paragraph.DoesNotExist:
                error_count += 1
                continue
            except Exception as e:
                error_count += 1
                print(f"Error processing paragraph {paragraph_id}: {str(e)}")
                continue
        
        return {
            'processed': processed_count,
            'errors': error_count,
            'total': len(paragraph_ids)
        }
        
    except Exception as e:
        self.retry(countdown=60, max_retries=3, exc=e)


@shared_task
def cleanup_old_data():
    """
    Scheduled task to clean up old data.
    
    Removes paragraphs older than 1 year and updates word frequencies accordingly.
    This is a maintenance task that runs periodically.
    """
    try:
        # Calculate cutoff date (1 year ago)
        cutoff_date = timezone.now() - timedelta(days=365)
        
        # Get old paragraphs
        old_paragraphs = Paragraph.objects.filter(created_at__lt=cutoff_date)
        
        deleted_count = 0
        
        for paragraph in old_paragraphs:
            # Get word frequencies for this paragraph
            paragraph_word_freqs = ParagraphWordFrequency.objects.filter(paragraph=paragraph)
            
            # Update user's overall word frequencies
            for pwf in paragraph_word_freqs:
                try:
                    user_word_freq = WordFrequency.objects.get(
                        user=paragraph.user,
                        word=pwf.word
                    )
                    user_word_freq.frequency -= pwf.frequency
                    
                    if user_word_freq.frequency <= 0:
                        user_word_freq.delete()
                    else:
                        user_word_freq.save()
                        
                except WordFrequency.DoesNotExist:
                    continue
            
            # Delete the paragraph (this will cascade delete paragraph word frequencies)
            paragraph.delete()
            deleted_count += 1
        
        return {
            'deleted_paragraphs': deleted_count,
            'cutoff_date': cutoff_date.isoformat()
        }
        
    except Exception as e:
        print(f"Error in cleanup task: {str(e)}")
        return {'error': str(e)}