from django.db import models

from common.models import BaseModel


class Session(BaseModel):
    track = models.ForeignKey(
        "events.Track",
        on_delete=models.CASCADE,
        related_name="sessions",
    )
    speakers = models.ManyToManyField(
        "speakers.Speaker",
        related_name="sessions",
        blank=True,
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_time__gt=models.F("start_time")),
                name="session_end_after_start",
            ),
        ]

    def __str__(self):
        return self.title