from django.urls import path

from apps.events.views.event_admin_views import (
    EventListCreateView,
    EventManageView,
)

urlpatterns = [
    path("", EventListCreateView.as_view(), name="admin_event_list"),
    path("<int:pk>/", EventManageView.as_view(), name="admin_event_detail"),
]