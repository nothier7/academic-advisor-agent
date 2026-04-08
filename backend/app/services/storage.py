from __future__ import annotations

from uuid import uuid4

from app.core.config import get_settings


class StorageService:
    """Uploads transcript bytes either to Supabase Storage or a local dev path."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def upload_transcript(self, filename: str, file_bytes: bytes) -> str:
        if self.settings.use_real_supabase and self.settings.supabase_url and self.settings.supabase_key:
            return self._upload_to_supabase(filename, file_bytes)
        return self._build_local_path(filename)

    def _upload_to_supabase(self, filename: str, file_bytes: bytes) -> str:
        try:
            from supabase import create_client
        except ImportError as exc:
            raise RuntimeError("supabase package is not installed") from exc

        client = create_client(self.settings.supabase_url, self.settings.supabase_key)
        object_path = f"{uuid4()}-{filename}"
        client.storage.from_(self.settings.transcript_bucket).upload(
            path=object_path,
            file=file_bytes,
            file_options={"content-type": "application/pdf"},
        )
        return f"supabase://{self.settings.transcript_bucket}/{object_path}"

    @staticmethod
    def _build_local_path(filename: str) -> str:
        return f"local://transcripts/{uuid4()}-{filename}"

