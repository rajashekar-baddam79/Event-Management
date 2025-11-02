from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('events', views.EventViewSet, basename='event')


urlpatterns = [
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),

    # Event URLs (full CRUD)
    path('', include(router.urls)),
    #path('events/', views.EventViewSet.as_view()), #POST Create a new event (authenticated users only)
    # path('events/', views.EventViewSet.as_view()), GET List all public events (with pagination)
    # path('events/{id}/', views.EventViewSet.as_view()), GET details of a specific event.
    # path('events/{id}/', views.EventViewSet.as_view()), PUT Update an event (only the organizer can edit).
    # path('events/{id}/', views.EventViewSet.as_view()), Delete an event (only the organizer)

    # RSVP URLs
    path('events/<int:event_id>/rsvp/', views.RSVPViewSet.as_view({'post': 'create'}), name='rsvp-create'),
    path('events/<int:event_id>/rsvp/<int:user_id>/', views.RSVPViewSet.as_view({'patch': 'partial_update'}), name='rsvp-update'),
    # Review URLs
    path('events/<int:event_id>/reviews/', views.ReviewViewSet.as_view({'get': 'list', 'post': 'create'})),
]
