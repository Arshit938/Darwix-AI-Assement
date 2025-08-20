import uuid
import requests
from django.core.files.base import ContentFile
from django.http import StreamingHttpResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from .models import Transcription
from .serializers import TranscriptionRequestSerializer
from .tasks import transcribe_audio  # Celery task
import os 
from rest_framework.permissions import IsAuthenticated
import time, json

class TranscribeView(APIView):
    """
    POST /api/v1/transcribe
    Returns a task_id immediately and enqueues Celery task.
    """

    def post(self, request):
        try:
            serializer = TranscriptionRequestSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)

            payload = serializer.validated_data

            # Step 1: Create DB entry without file
            transcription = Transcription.objects.create(
                status="pending"
            )

            # Step 2: Attach file afterwards
            if payload.get("file"):
                file_obj = payload["file"]
                file_name = f"{transcription.task_id}{os.path.splitext(file_obj.name)[-1]}"
                transcription.audio_file.save(file_name, file_obj, save=True)

            elif payload.get("url"):
                audio_url = payload["url"]
                resp = requests.get(audio_url, stream=True, timeout=15)
                if resp.status_code != 200:
                    transcription.status = "failed"
                    transcription.error_message = "Could not download file from URL"
                    transcription.save(update_fields=["status", "error_message"])
                    return Response({"error": "Could not download file from URL"}, status=400)

                file_name = f"{transcription.task_id}.mp3"
                file_content = ContentFile(resp.content)
                transcription.audio_file.save(file_name, file_content, save=True)

            # Step 3: Enqueue Celery task
            transcribe_audio.delay(transcription.task_id)

            return Response(
                {
                    "task_id": transcription.task_id,
                    "message":"task created successfully",
                    "status":"success"
                }, status=status.HTTP_202_ACCEPTED)
        except Exception as e:
            return Response(
                {
                    "status":"error",
                    "message":f"Error -> {e}"
                },status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )



class TranscriptionStreamView(APIView):
    """
    GET /api/v1/transcribe/{task_id}/stream
    Streams transcription progress/results via SSE.
    """
    def get(self, request, task_id):
        transcription = get_object_or_404(Transcription, task_id=task_id)

        def event_stream():
            try:
                while True:
                    transcription.refresh_from_db()

                    if transcription.status == "completed":
                        # Final structured output
                        data = {
                            "language": transcription.language,
                            "duration_sec": transcription.duration_sec,
                            "transcript": transcription.final_transcript,  # should be list of {word, start, end, speaker}
                            "speakers": transcription.speakers,            # list of {id, total_sec}
                            "confidence": transcription.confidence,
                        }
                        yield f"data: {json.dumps(data)}\n\n"
                        break

                    elif transcription.status == "failed":
                        yield f"data: {{\"error\": \"Transcription failed\"}}\n\n"
                        break

                    else:
                        # Partial streaming output
                        # assuming transcription.partial_transcript is a growing list of words
                        yield f"data: {json.dumps({'partial': transcription.partial_transcript})}\n\n"

                    time.sleep(2)  # polling interval
            except Exception as e:
                yield f"data: {{\"error\": \"Transcription failed\"}}\n\n"

        return StreamingHttpResponse(event_stream(), content_type="text/event-stream")

