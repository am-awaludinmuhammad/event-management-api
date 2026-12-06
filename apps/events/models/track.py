from django.db import models

from apps.events.models.event import Event
from common.models import BaseModel


class Track(BaseModel):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="tracks",
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["event", "name"],
                name="unique_track_name_per_event",
            ),
        ]

    def __str__(self):
        return f"{self.event.title} - {self.name}"