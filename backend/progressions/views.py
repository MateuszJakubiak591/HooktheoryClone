import json

from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Progression
from .serializers import save_chords, serialize_progression, validate_progression_payload
from .theory import diatonic_chords, suggestions_for


def _json_body(request):
    if not request.body:
        return {}
    try:
        return json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return None


def health(request):
    return JsonResponse({"status": "ok"})


@csrf_exempt
@require_http_methods(["GET", "POST", "OPTIONS"])
def progressions(request):
    if request.method == "OPTIONS":
        return JsonResponse({})

    if request.method == "GET":
        query = Progression.objects.prefetch_related("chords")
        search = request.GET.get("search", "").strip()
        mode = request.GET.get("mode", "").strip()
        if search:
            query = query.filter(title__icontains=search)
        if mode in {"major", "minor"}:
            query = query.filter(mode=mode)
        return JsonResponse({"results": [serialize_progression(item) for item in query[:50]]})

    payload = _json_body(request)
    if payload is None:
        return JsonResponse({"errors": {"body": "Invalid JSON."}}, status=400)

    clean, errors = validate_progression_payload(payload)
    if errors:
        return JsonResponse({"errors": errors}, status=400)

    with transaction.atomic():
        progression = Progression.objects.create(
            title=clean["title"],
            description=clean.get("description", ""),
            key=clean.get("key", "C"),
            mode=clean.get("mode", "major"),
            tempo=clean.get("tempo", 96),
            time_signature=clean.get("timeSignature", "4/4"),
            tags=clean.get("tags", []),
            is_public=clean.get("isPublic", True),
        )
        save_chords(progression, clean["chords"])

    progression = Progression.objects.prefetch_related("chords").get(pk=progression.pk)
    return JsonResponse(serialize_progression(progression), status=201)


@csrf_exempt
@require_http_methods(["GET", "PATCH", "DELETE", "OPTIONS"])
def progression_detail(request, progression_id):
    if request.method == "OPTIONS":
        return JsonResponse({})

    progression = get_object_or_404(Progression.objects.prefetch_related("chords"), pk=progression_id)

    if request.method == "GET":
        return JsonResponse(serialize_progression(progression))

    if request.method == "DELETE":
        progression.delete()
        return JsonResponse({}, status=204)

    payload = _json_body(request)
    if payload is None:
        return JsonResponse({"errors": {"body": "Invalid JSON."}}, status=400)

    clean, errors = validate_progression_payload(payload, partial=True)
    if errors:
        return JsonResponse({"errors": errors}, status=400)

    field_map = {
        "title": "title",
        "description": "description",
        "key": "key",
        "mode": "mode",
        "tempo": "tempo",
        "timeSignature": "time_signature",
        "tags": "tags",
        "isPublic": "is_public",
    }

    with transaction.atomic():
        for api_field, model_field in field_map.items():
            if api_field in clean:
                setattr(progression, model_field, clean[api_field])
        progression.save()
        if "chords" in clean:
            save_chords(progression, clean["chords"])

    progression = Progression.objects.prefetch_related("chords").get(pk=progression.pk)
    return JsonResponse(serialize_progression(progression))


def theory_suggestions(request):
    mode = request.GET.get("mode", "major")
    if mode not in {"major", "minor"}:
        mode = "major"
    return JsonResponse(
        {
            "diatonicChords": diatonic_chords(mode),
            "progressionIdeas": suggestions_for(mode),
        }
    )
