from django.shortcuts import render, get_object_or_404
from rest_framework import viewsets, mixins, generics
from rest_framework.pagination import PageNumberPagination
from .serializers import EventSerializer, RSVPSerializer, ReviewSerializer, UserRegistrationSerializer
from .models import Event, RSVP, Review
from .permissions import IsOrganizerOrReadOnly, IsInvitedToPrivateEvent
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Q
from rest_framework.response import Response

# Create your views here.

class UserRegistrationView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]  # Anyone can register


class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = [IsAuthenticated, IsOrganizerOrReadOnly, IsInvitedToPrivateEvent]

    def get_queryset(self):
        user = self.request.user
        return Event.objects.filter(
        Q(is_public=True) |
        Q(organizer=user) |
        Q(invited_users=user)
        ).distinct()

    def perform_create(self, serializer):
        user = self.request.user
        # Ensure userprofile exists or adjust organizer field accordingly
        if hasattr(user, 'userprofile'):
            organizer = user.userprofile
        else:
            organizer = None  # or create profile here if necessary
        serializer.save(organizer=organizer or user)

class RSVPViewSet(viewsets.GenericViewSet, mixins.CreateModelMixin, mixins.UpdateModelMixin):
    serializer_class = RSVPSerializer
    permission_classes = [IsAuthenticated]

    def get_event(self):
        return get_object_or_404(Event, id=self.kwargs['event_id'])

    def get_queryset(self):
        event = self.get_event()
        return RSVP.objects.filter(event=event)

    def perform_create(self, serializer):
        serializer.save(event=self.get_event(), user=self.request.user)

    def partial_update(self, request, *args, **kwargs):
        event = self.get_event()
        user_id = self.kwargs.get('user_id')
        rsvp = get_object_or_404(RSVP, event=event, user__id=user_id)
        serializer = self.get_serializer(rsvp, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    
class ReviewViewSet(viewsets.GenericViewSet, mixins.CreateModelMixin, mixins.ListModelMixin):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_event(self):
        return get_object_or_404(Event, id=self.kwargs['event_id'])

    def get_queryset(self):
        event = self.get_event()
        return Review.objects.filter(event=event)

    def perform_create(self, serializer):
        serializer.save(event=self.get_event(), user=self.request.user)


