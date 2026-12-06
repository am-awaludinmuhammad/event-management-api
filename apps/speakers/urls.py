from django.urls import path

from apps.speakers.views import SpeakerDetailView, SpeakerListCreateView

urlpatterns = [
    path("", SpeakerListCreateView.as_view(), name="speaker_list"),
    path("<int:pk>/", SpeakerDetailView.as_view(), name="speaker_detail"),
]