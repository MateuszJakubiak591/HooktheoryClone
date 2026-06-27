from decimal import Decimal, InvalidOperation

from .models import Chord, Progression


VALID_KEYS = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
VALID_MODES = {"major", "minor"}
VALID_QUALITIES = {choice[0] for choice in Chord.QUALITY_CHOICES}


def serialize_chord(chord):
    return {
        "id": chord.id,
        "position": chord.position,
        "degree": chord.degree,
        "accidental": chord.accidental,
        "quality": chord.quality,
        "inversion": chord.inversion,
        "durationBeats": float(chord.duration_beats),
        "lyricHint": chord.lyric_hint,
    }


def serialize_progression(progression):
    return {
        "id": progression.id,
        "title": progression.title,
        "description": progression.description,
        "key": progression.key,
        "mode": progression.mode,
        "tempo": progression.tempo,
        "timeSignature": progression.time_signature,
        "tags": progression.tags,
        "isPublic": progression.is_public,
        "createdAt": progression.created_at.isoformat(),
        "updatedAt": progression.updated_at.isoformat(),
        "chords": [serialize_chord(chord) for chord in progression.chords.all()],
    }


def validate_progression_payload(payload, partial=False):
    errors = {}
    data = {}

    title = payload.get("title")
    if title is not None:
        title = str(title).strip()
        if not title:
            errors["title"] = "Title cannot be empty."
        elif len(title) > 120:
            errors["title"] = "Title is too long."
        else:
            data["title"] = title
    elif not partial:
        errors["title"] = "Title is required."

    for field in ["description", "key", "mode", "timeSignature"]:
        if field in payload:
            value = str(payload.get(field, "")).strip()
            data[field] = value

    if "key" in data and data["key"] not in VALID_KEYS:
        errors["key"] = "Unsupported key."
    if "mode" in data and data["mode"] not in VALID_MODES:
        errors["mode"] = "Unsupported mode."

    if "tempo" in payload:
        try:
            tempo = int(payload["tempo"])
            if tempo < 40 or tempo > 240:
                raise ValueError
            data["tempo"] = tempo
        except (TypeError, ValueError):
            errors["tempo"] = "Tempo must be between 40 and 240 BPM."

    if "tags" in payload:
        tags = payload["tags"]
        if isinstance(tags, str):
            tags = [tag.strip() for tag in tags.split(",") if tag.strip()]
        if not isinstance(tags, list) or any(not isinstance(tag, str) for tag in tags):
            errors["tags"] = "Tags must be a list of strings."
        else:
            data["tags"] = [tag[:32] for tag in tags[:8]]

    if "isPublic" in payload:
        data["isPublic"] = bool(payload["isPublic"])

    chords = payload.get("chords")
    if chords is not None:
        if not isinstance(chords, list) or not chords:
            errors["chords"] = "At least one chord is required."
        else:
            chord_errors = []
            clean_chords = []
            for index, chord in enumerate(chords):
                clean, error = validate_chord_payload(chord, index)
                clean_chords.append(clean)
                if error:
                    chord_errors.append({"index": index, "errors": error})
            if chord_errors:
                errors["chords"] = chord_errors
            else:
                data["chords"] = clean_chords
    elif not partial:
        errors["chords"] = "At least one chord is required."

    return data, errors


def validate_chord_payload(payload, index):
    errors = {}

    try:
        degree = int(payload.get("degree"))
        if degree < 1 or degree > 7:
            raise ValueError
    except (TypeError, ValueError):
        errors["degree"] = "Degree must be from 1 to 7."
        degree = 1

    quality = payload.get("quality")
    if quality not in VALID_QUALITIES:
        errors["quality"] = "Unsupported chord quality."
        quality = "maj"

    try:
        duration = Decimal(str(payload.get("durationBeats", 4)))
        if duration <= 0 or duration > 16:
            raise ValueError
    except (InvalidOperation, ValueError):
        errors["durationBeats"] = "Duration must be between 0 and 16 beats."
        duration = Decimal("4")

    try:
        inversion = int(payload.get("inversion", 0))
        if inversion < 0 or inversion > 3:
            raise ValueError
    except (TypeError, ValueError):
        errors["inversion"] = "Inversion must be 0, 1, 2, or 3."
        inversion = 0

    accidental = str(payload.get("accidental", "")).strip()
    if accidental not in {"", "b", "#"}:
        errors["accidental"] = "Accidental must be empty, b, or #."

    return {
        "position": int(payload.get("position", index)),
        "degree": degree,
        "quality": quality,
        "duration_beats": duration,
        "inversion": inversion,
        "accidental": accidental,
        "lyric_hint": str(payload.get("lyricHint", "")).strip()[:80],
    }, errors


def save_chords(progression, clean_chords):
    progression.chords.all().delete()
    for index, chord in enumerate(clean_chords):
        data = {**chord, "position": index}
        Chord.objects.create(progression=progression, **data)
