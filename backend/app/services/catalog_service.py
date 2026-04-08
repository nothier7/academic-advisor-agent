from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class CatalogService:
    def __init__(self) -> None:
        self._course_catalog = self._load_json("course_catalog.json")
        self._requirements = self._load_json("degree_requirements.json")
        self._career_profiles = self._load_json("career_profiles.json")
        self._advising_documents = self._load_json("advising_documents.json")

    @staticmethod
    def _load_json(filename: str) -> Any:
        with open(DATA_DIR / filename, "r", encoding="utf-8") as file_handle:
            return json.load(file_handle)

    def get_course_catalog(self) -> List[Dict[str, Any]]:
        return self._course_catalog["courses"]

    def get_degree_requirements(self, program_id: str = "ccny-cs") -> Dict[str, Any]:
        if self._requirements["program_id"] != program_id:
            raise ValueError(f"Unsupported program id: {program_id}")
        return self._requirements

    def get_career_profile(self, career_path: str) -> Dict[str, Any]:
        profiles = self._career_profiles["profiles"]
        if career_path not in profiles:
            raise ValueError(f"Unsupported career path: {career_path}")
        return profiles[career_path]

    def get_advising_documents(self) -> List[Dict[str, Any]]:
        return self._advising_documents["documents"]

