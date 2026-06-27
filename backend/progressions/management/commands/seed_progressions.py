from django.core.management.base import BaseCommand

from progressions.models import Chord, Progression


DEMO_PROGRESSIONS = [
    {
        "title": "Bright pop loop",
        "description": "A clean I-V-vi-IV loop for chorus sketches.",
        "key": "C",
        "mode": "major",
        "tempo": 104,
        "tags": ["pop", "chorus"],
        "chords": [(1, "maj"), (5, "maj"), (6, "min"), (4, "maj")],
    },
    {
        "title": "Minor cinematic lift",
        "description": "A moody minor loop with a rising color change.",
        "key": "A",
        "mode": "minor",
        "tempo": 82,
        "tags": ["cinematic", "minor"],
        "chords": [(1, "min"), (6, "maj"), (3, "maj"), (7, "maj")],
    },
    {
        "title": "Jazz cadence sketch",
        "description": "Short ii-V-I idea with seventh chords.",
        "key": "F",
        "mode": "major",
        "tempo": 118,
        "tags": ["jazz", "cadence"],
        "chords": [(2, "min7"), (5, "dom7"), (1, "maj7")],
    },
]


class Command(BaseCommand):
    help = "Create demo progressions for local development."

    def handle(self, *args, **options):
        created = 0
        for item in DEMO_PROGRESSIONS:
            progression, was_created = Progression.objects.get_or_create(
                title=item["title"],
                defaults={
                    "description": item["description"],
                    "key": item["key"],
                    "mode": item["mode"],
                    "tempo": item["tempo"],
                    "tags": item["tags"],
                },
            )
            if not was_created:
                continue
            for index, (degree, quality) in enumerate(item["chords"]):
                Chord.objects.create(
                    progression=progression,
                    position=index,
                    degree=degree,
                    quality=quality,
                    duration_beats=4,
                )
            created += 1

        self.stdout.write(self.style.SUCCESS(f"Seeded {created} progression(s)."))
