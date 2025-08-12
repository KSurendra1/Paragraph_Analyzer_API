"""
User serializers.
"""
from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    
    Handles user registration with password validation and confirmation.
    """
    
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        validators=[validate_password],
        help_text='Password must be at least 8 characters long'
    )
    password_confirm = serializers.CharField(
        write_only=True,
        help_text='Confirm your password'
    )
    
    class Meta:
        model = User
        fields = (
            'id',
            'name',
            'email',
            'date_of_birth',
            'password',
            'password_confirm',
            'created_at'
        )
        read_only_fields = ('id', 'created_at')
        extra_kwargs = {
            'name': {'required': True},
            'email': {'required': True},
        }
    
    def validate(self, attrs):
        """Validate password confirmation."""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError(
                {'password_confirm': 'Password confirmation does not match.'}
            )
        return attrs
    
    def create(self, validated_data):
        """Create a new user instance."""
        # Remove password_confirm from validated_data
        validated_data.pop('password_confirm', None)
        
        # Create user with encrypted password
        user = User.objects.create_user(
            username=validated_data['email'],  # Use email as username
            email=validated_data['email'],
            name=validated_data['name'],
            date_of_birth=validated_data.get('date_of_birth'),
            password=validated_data['password']
        )
        
        return user


class UserLoginSerializer(serializers.Serializer):
    """
    Serializer for user login.
    
    Handles user authentication with email and password.
    """
    
    email = serializers.EmailField(help_text='User email address')
    password = serializers.CharField(
        write_only=True,
        help_text='User password'
    )
    
    def validate(self, attrs):
        """Validate user credentials."""
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            user = authenticate(
                request=self.context.get('request'),
                username=email,  # Use email as username
                password=password
            )
            
            if not user:
                raise serializers.ValidationError(
                    'Invalid email or password.'
                )
            
            if not user.is_active:
                raise serializers.ValidationError(
                    'User account is deactivated.'
                )
            
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError(
                'Email and password are required.'
            )


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for user data.
    
    Used for retrieving and updating user information.
    """
    
    class Meta:
        model = User
        fields = (
            'id',
            'name',
            'email',
            'date_of_birth',
            'created_at',
            'updated_at'
        )
        read_only_fields = ('id', 'created_at', 'updated_at')