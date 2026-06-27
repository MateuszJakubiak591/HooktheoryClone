from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Progression",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=120)),
                ("description", models.TextField(blank=True)),
                ("key", models.CharField(default="C", max_length=8)),
                ("mode", models.CharField(choices=[("major", "Major"), ("minor", "Minor")], default="major", max_length=12)),
                ("tempo", models.PositiveIntegerField(default=96)),
                ("time_signature", models.CharField(default="4/4", max_length=8)),
                ("tags", models.JSONField(blank=True, default=list)),
                ("is_public", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["-updated_at"]},
        ),
        migrations.CreateModel(
            name="Chord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("position", models.PositiveIntegerField()),
                ("degree", models.PositiveSmallIntegerField()),
                ("accidental", models.CharField(blank=True, max_length=2)),
                ("quality", models.CharField(choices=[("maj", "Major"), ("min", "Minor"), ("dim", "Diminished"), ("aug", "Augmented"), ("sus2", "Suspended 2"), ("sus4", "Suspended 4"), ("maj7", "Major 7"), ("min7", "Minor 7"), ("dom7", "Dominant 7")], max_length=8)),
                ("inversion", models.PositiveSmallIntegerField(default=0)),
                ("duration_beats", models.DecimalField(decimal_places=2, default=4, max_digits=4)),
                ("lyric_hint", models.CharField(blank=True, max_length=80)),
                ("progression", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="chords", to="progressions.progression")),
            ],
            options={"ordering": ["position"]},
        ),
        migrations.AddConstraint(
            model_name="chord",
            constraint=models.UniqueConstraint(fields=("progression", "position"), name="unique_chord_position"),
        ),
    ]
