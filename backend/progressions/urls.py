from django.urls import path

from . import views


urlpatterns = [
    path("health/", views.health, name="health"),
    path("progressions/", views.progressions, name="progressions"),
    path("progressions/<int:progression_id>/", views.progression_detail, name="progression-detail"),
    path("theory/suggestions/", views.theory_suggestions, name="theory-suggestions"),
]
