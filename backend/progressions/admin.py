from django.contrib import admin

from .models import Chord, Progression


class ChordInline(admin.TabularInline):
    model = Chord
    extra = 0


@admin.register(Progression)
class ProgressionAdmin(admin.ModelAdmin):
    list_display = ("title", "key", "mode", "tempo", "is_public", "updated_at")
    list_filter = ("mode", "is_public", "key")
    search_fields = ("title", "description", "tags")
    inlines = [ChordInline]
