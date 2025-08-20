from django.urls import path
from .views import TranscribeView, TranscriptionStreamView

urlpatterns = [
    path("v1/transcribe/", TranscribeView.as_view(), name="transcribe"),
    path("v1/transcribe/<uuid:task_id>/stream", TranscriptionStreamView.as_view(), name="transcribe-stream"),
]
