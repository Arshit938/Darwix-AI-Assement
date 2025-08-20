import uuid
from django.db import models


class Transcription(models.Model):
    task_id = models.UUIDField(max_length=255, unique=True, primary_key=True, default=uuid.uuid4)
    status = models.CharField(max_length=20, default="pending")  # pending, processing, completed, failed
    file_path = models.TextField(null=True, blank=True)

    # partials for SSE
    partial_transcript = models.JSONField(default=list, blank=True)
    audio_file = models.FileField(upload_to="transcriptions/",null=True,blank=True)

    # final results
    language = models.CharField(max_length=10, null=True, blank=True)
    duration_sec = models.IntegerField(null=True, blank=True)
    final_transcript = models.JSONField(default=list, blank=True)  # [{"word":..,"start":..,"end":..,"speaker":..}]
    speakers = models.JSONField(default=list, blank=True)         # [{"id":..,"total_sec":..}]
    confidence = models.FloatField(null=True, blank=True)
    error_message = models.TextField(null=True,blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

