"""
Paragraph views.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q
from drf_spectacular.utils import extend_schema, OpenApiParameter
from .models import Paragraph, ParagraphWordFrequency
from .serializers import (
    ParagraphSubmissionSerializer,
    ParagraphSerializer,
    ParagraphSearchResultSerializer
)
from .tasks import process_paragraphs


@extend_schema(
    request=ParagraphSubmissionSerializer,
    responses={
        201: {
            'type': 'object',
            'properties': {
                'message': {'type': 'string'},
                'paragraphs_created': {'type': 'integer'},
                'task_id': {'type': 'string'}
            }
        },
        400: 'Bad Request - Validation errors'
    },
    description='Submit multiple paragraphs for processing',
    summary='Submit Paragraphs'
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_paragraphs(request):
    """
    Submit multiple paragraphs for processing.
    
    Accepts paragraphs separated by double newlines and queues them
    for asynchronous word frequency processing.
    """
    serializer = ParagraphSubmissionSerializer(data=request.data)
    
    if serializer.is_valid():
        content = serializer.validated_data['content']
        
        # Split content by double newlines
        paragraph_texts = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        # Create paragraph objects
        paragraphs = []
        for text in paragraph_texts:
            paragraph = Paragraph.objects.create(
                user=request.user,
                content=text
            )
            paragraphs.append(paragraph)
        
        # Queue paragraphs for async processing
        paragraph_ids = [str(p.id) for p in paragraphs]
        task = process_paragraphs.delay(paragraph_ids)
        
        return Response({
            'message': f'Successfully submitted {len(paragraphs)} paragraphs for processing',
            'paragraphs_created': len(paragraphs),
            'task_id': task.id
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    parameters=[
        OpenApiParameter(
            name='word',
            type=str,
            location=OpenApiParameter.QUERY,
            required=True,
            description='Word to search for in paragraphs'
        )
    ],
    responses={
        200: ParagraphSearchResultSerializer(many=True),
        400: 'Bad Request - Missing word parameter'
    },
    description='Search for paragraphs containing a specific word, ordered by frequency',
    summary='Search Paragraphs by Word'
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def search_paragraphs(request):
    """
    Search for paragraphs containing a specific word.
    
    Returns top 10 paragraphs with highest occurrences of the word
    for the authenticated user, sorted by frequency in descending order.
    """
    search_word = request.query_params.get('word')
    
    if not search_word:
        return Response({
            'error': 'Word parameter is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    search_word = search_word.lower().strip()
    
    if not search_word:
        return Response({
            'error': 'Word parameter cannot be empty'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Find paragraphs containing the word, ordered by frequency
    paragraph_word_freqs = ParagraphWordFrequency.objects.filter(
        paragraph__user=request.user,
        word=search_word,
        paragraph__processed=True
    ).select_related('paragraph').order_by('-frequency')[:10]
    
    # Extract paragraphs from the results
    paragraphs = [pwf.paragraph for pwf in paragraph_word_freqs]
    
    # Serialize the results
    serializer = ParagraphSearchResultSerializer(
        paragraphs,
        many=True,
        context={'search_word': search_word}
    )
    
    return Response({
        'word': search_word,
        'total_found': len(paragraphs),
        'results': serializer.data
    }, status=status.HTTP_200_OK)


@extend_schema(
    responses={
        200: ParagraphSerializer(many=True)
    },
    description='Get all paragraphs for the authenticated user',
    summary='List User Paragraphs'
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_paragraphs(request):
    """
    List all paragraphs for the authenticated user.
    
    Returns paginated list of user's paragraphs ordered by creation date.
    """
    paragraphs = Paragraph.objects.filter(user=request.user).order_by('-created_at')
    serializer = ParagraphSerializer(paragraphs, many=True)
    
    return Response({
        'total': paragraphs.count(),
        'results': serializer.data
    }, status=status.HTTP_200_OK)