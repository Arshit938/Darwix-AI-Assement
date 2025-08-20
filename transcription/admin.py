from django.contrib import admin
from .models import Transcription


@admin.register(Transcription)
class TranscriptionAdmin(admin.ModelAdmin):
    list_display = (
        "task_id",
        "status",
        "language",
        "duration_sec",
        "confidence",
        "created_at",
    )
    list_filter = ("status", "language", "created_at")
    search_fields = ("task_id", "language")
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)

    # Optional: collapse JSON fields for cleaner view
    fieldsets = (
        (None, {
            "fields": (
                "task_id",
                "status",
                "file_path",
                "audio_file",
                "language",
                "duration_sec",
                "confidence",
                "created_at",
            )
        }),
        ("Partial Results", {
            "classes": ("collapse",),
            "fields": ("partial_transcript",),
        }),
        ("Final Results", {
            "classes": ("collapse",),
            "fields": ("final_transcript", "speakers"),
        }),
    )

