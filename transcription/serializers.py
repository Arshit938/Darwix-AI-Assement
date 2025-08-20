from rest_framework import serializers
from pydub import AudioSegment
import os
from urllib.parse import urlparse
import tempfile
import requests

class TranscriptionRequestSerializer(serializers.Serializer):
    file = serializers.FileField(required=False)
    url = serializers.URLField(required=False)

    MAX_DURATION_SECONDS = 120 * 60  # 120 minutes
    ALLOWED_EXTENSIONS = [".mp3", ".wav", ".flac"]

    def validate(self, data):
        file = data.get("file")
        url = data.get("url")

        if not file and not url:
            raise serializers.ValidationError("You must provide either a file or a URL.")
        if file and url:
            raise serializers.ValidationError("Provide either a file or a URL, not both.")

        # --- File validation ---
        if file:
            ext = os.path.splitext(file.name)[-1].lower()
            if ext not in self.ALLOWED_EXTENSIONS:
                raise serializers.ValidationError(
                    f"Unsupported file type. Allowed: {', '.join(self.ALLOWED_EXTENSIONS)}"
                )

            # Write uploaded file to a temp file for duration check
            with tempfile.NamedTemporaryFile(delete=True, suffix=ext) as tmp:
                for chunk in file.chunks():
                    tmp.write(chunk)
                tmp.flush()

                try:
                    audio = AudioSegment.from_file(tmp.name)
                    duration = len(audio) / 1000.0  # seconds
                except Exception as e:
                    raise serializers.ValidationError(f"Failed to read audio file: {e}")

                if duration > self.MAX_DURATION_SECONDS:
                    raise serializers.ValidationError(
                        f"Audio too long ({duration/60:.1f} min). Max allowed is 120 minutes."
                    )

        # --- URL validation ---
        if url:
            path = urlparse(url).path
            ext = os.path.splitext(path)[-1].lower()
            if ext not in self.ALLOWED_EXTENSIONS:
                raise serializers.ValidationError(
                    f"Unsupported URL file type. Allowed: {', '.join(self.ALLOWED_EXTENSIONS)}"
                )

            with tempfile.NamedTemporaryFile(delete=True, suffix=ext) as tmp:
                r = requests.get(url, stream=True, timeout=15)
                for chunk in r.iter_content(1024 * 1024):
                    tmp.write(chunk)
                tmp.flush()

                try:
                    audio = AudioSegment.from_file(tmp.name)
                    duration = len(audio) / 1000.0  # seconds
                except Exception as e:
                    raise serializers.ValidationError(f"Failed to read audio file: {e}")

                if duration > self.MAX_DURATION_SECONDS:
                    raise serializers.ValidationError(
                        f"Audio too long ({duration/60:.1f} min). Max allowed is 120 minutes."
                    )

        return data
