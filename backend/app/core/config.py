from dataclasses import dataclass
import os


def _read_bool(name: str, default: bool = False) -> bool:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default
    return raw_value.lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_name: str = "Academic Advisor Agent API"
    program_scope: str = "CCNY CS"
    transcript_bucket: str = "transcripts"
    documents_bucket: str = "advising-documents"
    default_student_id: str = "demo-student"
    default_max_credits: int = 18
    default_start_term: str = "Fall"
    supabase_url: str = os.getenv("SUPABASE_URL", "")
    supabase_key: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
    use_real_supabase: bool = _read_bool("USE_REAL_SUPABASE", default=False)
    enable_llamaindex: bool = _read_bool("ENABLE_LLAMAINDEX", default=False)


def get_settings() -> Settings:
    return Settings()

