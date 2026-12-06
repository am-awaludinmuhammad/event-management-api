from apps.events.views.event_public_views import EventDetailView, EventListView
from django.urls import path

urlpatterns = [
    path("", EventListView.as_view(), name="event_list"),
    path("<slug:slug>/", EventDetailView.as_view(), name="event_detail"),
]