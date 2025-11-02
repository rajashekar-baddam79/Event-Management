from rest_framework import serializers
from .models import UserProfile, Event, RSVP, Review
from django.contrib.auth.models import User


class UserRegistrationSerializer(serializers.ModelSerializer):
    # Fields for UserProfile extension
    full_name = serializers.CharField(write_only=True)
    bio = serializers.CharField(required=False, allow_blank=True)
    location = serializers.CharField(required=False, allow_blank=True)
    profile_picture = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = ('username', 'password', 'email', 'full_name', 'bio', 'location', 'profile_picture')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        # Extract profile fields
        full_name = validated_data.pop('full_name')
        bio = validated_data.pop('bio', '')
        location = validated_data.pop('location', '')
        profile_picture = validated_data.pop('profile_picture', None)

        password = validated_data.pop('password')

         # Create user
        user = User.objects.create_user(password=password, **validated_data)

         # Create user profile record
        UserProfile.objects.create(
            user=user,
            full_name=full_name,
            bio=bio,
            location=location,
            profile_picture=profile_picture,
        )
        return user
    
class EventSerializer(serializers.ModelSerializer):
    organizer = serializers.StringRelatedField(read_only=True)
    # Display invited users by username in GET/output
    invited_users = serializers.SlugRelatedField(
        many=True, read_only=True, slug_field='username'
    )
    # Accept IDs in POST/PATCH
    invited_users_ids = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), many=True, write_only=True, required=False
    )

    class Meta:
        model = Event
        fields = [
            'id', 'title', 'description', 'organizer', 'location',
            'start_time', 'end_time', 'is_public',
            'invited_users', 'invited_users_ids',
            'created_at', 'updated_at'
        ]

    def create(self, validated_data):
        invited_users = validated_data.pop('invited_users_ids', [])
        event = super().create(validated_data)
        if invited_users:
            event.invited_users.set(invited_users)
        return event

    def update(self, instance, validated_data):
        invited_users = validated_data.pop('invited_users_ids', None)
        event = super().update(instance, validated_data)
        if invited_users is not None:
            event.invited_users.set(invited_users)
        return event

class RSVPSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = RSVP
        fields = ['id', 'event', 'user', 'status']
        read_only_fields = ('event',)

class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = Review
        fields = ['id', 'event', 'user', 'rating', 'comment', 'created_at']
        read_only_fields = ('event',)

