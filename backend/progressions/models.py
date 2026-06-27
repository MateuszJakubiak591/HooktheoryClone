from django.db import models


class Progression(models.Model):
    MODE_CHOICES = [
        ("major", "Major"),
        ("minor", "Minor"),
    ]

    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    key = models.CharField(max_length=8, default="C")
    mode = models.CharField(max_length=12, choices=MODE_CHOICES, default="major")
    tempo = models.PositiveIntegerField(default=96)
    time_signature = models.CharField(max_length=8, default="4/4")
    tags = models.JSONField(default=list, blank=True)
    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title


class Chord(models.Model):
    QUALITY_CHOICES = [
        ("maj", "Major"),
        ("min", "Minor"),
        ("dim", "Diminished"),
        ("aug", "Augmented"),
        ("sus2", "Suspended 2"),
        ("sus4", "Suspended 4"),
        ("maj7", "Major 7"),
        ("min7", "Minor 7"),
        ("dom7", "Dominant 7"),
    ]

    progression = models.ForeignKey(Progression, related_name="chords", on_delete=models.CASCADE)
    position = models.PositiveIntegerField()
    degree = models.PositiveSmallIntegerField()
    accidental = models.CharField(max_length=2, blank=True)
    quality = models.CharField(max_length=8, choices=QUALITY_CHOICES)
    inversion = models.PositiveSmallIntegerField(default=0)
    duration_beats = models.DecimalField(max_digits=4, decimal_places=2, default=4)
    lyric_hint = models.CharField(max_length=80, blank=True)

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["progression", "position"], name="unique_chord_position")
        ]

    def __str__(self):
        return f"{self.progression.title}: {self.position}"
