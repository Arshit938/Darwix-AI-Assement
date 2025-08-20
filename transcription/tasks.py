
from celery import shared_task
from .models import Transcription
from collections import defaultdict
from celery import shared_task
from django.conf import settings
from pydub import AudioSegment
from openai import OpenAI

CHUNK_LENGTH_SEC = 30  # chunk length for long audio

# OpenAI client
client = OpenAI(api_key=settings.OPENAI_API_KEY)


@shared_task
def transcribe_audio(task_id):
    try:
        transcription = Transcription.objects.get(task_id=task_id)
        transcription.status = "processing"
        transcription.save(update_fields=["status"])

        file_path = transcription.audio_file.path

        # Split audio into chunks
        audio = AudioSegment.from_file(file_path)
        total_duration = len(audio) / 1000  # in seconds

        partial_transcript = []
        language_detected = None

        for start_sec in range(0, int(total_duration), CHUNK_LENGTH_SEC):
            end_sec = min(start_sec + CHUNK_LENGTH_SEC, int(total_duration))
            chunk_audio = audio[start_sec * 1000:end_sec * 1000]  # pydub uses ms
            chunk_path = f"{file_path}_chunk_{start_sec}_{end_sec}.wav"
            chunk_audio.export(chunk_path, format="wav")

            # Transcribe chunk with OpenAI Whisper API
            with open(chunk_path, "rb") as audio_file:
                response = client.audio.transcriptions.create(
                    model="whisper-1",  # or "gpt-4o-transcribe" if available
                    file=audio_file,
                    response_format="verbose_json",
                    timestamp_granularities=["word"],
                )

            if language_detected is None and hasattr(response, "language"):
                language_detected = response.language
                transcription.language = language_detected
                transcription.save(update_fields=["language"])

            # Map transcript words to speakers
            for word in response.words:
                # handle dict or object
                word_start = word.start
                word_end = word.end
                word_text = word.word

                partial_transcript.append({
                    "word": word_text,
                    "start": round(word_start, 2),
                    "end": round(word_end, 2),
                    "speaker": None,  # diarization placeholder
                })

            transcription.partial_transcript = partial_transcript
            transcription.save(update_fields=["partial_transcript"])

        # Save final transcript
        transcription.final_transcript = partial_transcript
        transcription.duration_sec = int(total_duration)
        transcription.status = "completed"
        transcription.save(update_fields=["final_transcript", "duration_sec", "status"])

    except Exception as e:
        transcription.status = "failed"

        # If model has error_message, save it. Otherwise only save status.
        if hasattr(transcription, "error_message"):
            transcription.error_message = str(e)
            transcription.save(update_fields=["status", "error_message"])
        else:
            transcription.save(update_fields=["status"])
