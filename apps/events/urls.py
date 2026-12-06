from django.urls import path

from apps.events.views.event_admin_views import (
    EventListCreateView,
    EventManageView,
)
from apps.events.views.event_public_views import EventDetailView, EventListView
from apps.events.views.session_views import SessionDetailView, SessionListCreateView
from apps.events.views.track_views import TrackDetailView, TrackListCreateView

urlpatterns = [
    path("events/", EventListView.as_view(), name="event_list"),
    path("events/<slug:slug>/", EventDetailView.as_view(), name="event_detail"),
    path("admin/events/", EventListCreateView.as_view(), name="admin_event_list"),
    path("admin/events/<int:pk>/", EventManageView.as_view(), name="admin_event_detail"),

    path("tracks/", TrackListCreateView.as_view(), name="track_list"),
    path("tracks/<int:pk>/", TrackDetailView.as_view(), name="track_detail"),

    path("sessions/", SessionListCreateView.as_view(), name="session_list"),
    path("sessions/<int:pk>/", SessionDetailView.as_view(), name="session_detail"),
]