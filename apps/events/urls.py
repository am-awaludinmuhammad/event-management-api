
from django.urls import path

from apps.events.views.event_admin_views import (
    EventListCreateView,
    EventManageView,
)
from apps.events.views.event_public_views import (
    EventDetailView,
    EventListView,
)
from apps.events.views.session_views import (
    SessionDetailView,
    SessionListCreateView,
)
from apps.events.views.track_views import (
    TrackDetailView,
    TrackListCreateView,
)
from apps.events.views.registration_views import (
  RegistrationCreateView, 
  RegistrationDeleteView,
  RegistrationListView,
)

urlpatterns = [
    # Public Events
    path("events/", EventListView.as_view(), name="event_list"),
    path("events/<slug:slug>/", EventDetailView.as_view(), name="event_detail"),
    path("registrations/", RegistrationCreateView.as_view(), name="registration_create",),

    # Admin Events
    path("admin/events/", EventListCreateView.as_view(), name="admin_event_list"),
    path("admin/events/<int:pk>/", EventManageView.as_view(), name="admin_event_detail"),

    # Admin Tracks
    path("admin/tracks/", TrackListCreateView.as_view(), name="admin_track_list"),
    path("admin/tracks/<int:pk>/", TrackDetailView.as_view(), name="admin_track_detail"),

    # Admin Sessions
    path("admin/sessions/", SessionListCreateView.as_view(), name="admin_session_list"),
    path("admin/sessions/<int:pk>/", SessionDetailView.as_view(), name="admin_session_detail"),

    path("admin/registrations/", RegistrationListView.as_view(), name="admin_registration_list",),
    path("admin/registrations/<int:pk>/", RegistrationDeleteView.as_view(), name="admin_registration_delete"),
]
