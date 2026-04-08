from __future__ import annotations

from typing import Dict, List

from app.core.config import get_settings
from app.schemas.planning import ContextChunk, MachineReadablePlan
from app.services.catalog_service import CatalogService


class RetrievalService:
    """Retrieves plan-relevant context. Uses LlamaIndex when enabled, falls back to keyword scoring locally."""

    def __init__(self, catalog_service: CatalogService) -> None:
        self.catalog_service = catalog_service
        self.settings = get_settings()
        self._documents = catalog_service.get_advising_documents()

    def retrieve_plan_context(
        self,
        plan: MachineReadablePlan,
        target_role: str,
        top_k: int = 4,
    ) -> List[ContextChunk]:
        if self.settings.enable_llamaindex:
            try:
                return self._retrieve_with_llamaindex(plan, target_role, top_k)
            except Exception:
                pass
        return self._retrieve_with_keyword_scoring(plan, target_role, top_k)

    def _retrieve_with_llamaindex(
        self,
        plan: MachineReadablePlan,
        target_role: str,
        top_k: int,
    ) -> List[ContextChunk]:
        from llama_index.core import Document, VectorStoreIndex

        query_terms = self._build_query_terms(plan, target_role)
        documents = [
            Document(
                text=document["text"],
                metadata={"source_id": document["source_id"], "title": document["title"]},
            )
            for document in self._documents
        ]
        index = VectorStoreIndex.from_documents(documents)
        query_engine = index.as_query_engine(similarity_top_k=top_k)
        response = query_engine.query(" ".join(query_terms))

        chunks: List[ContextChunk] = []
        for node in response.source_nodes:
            metadata = node.node.metadata
            chunks.append(
                ContextChunk(
                    source_id=metadata.get("source_id", "unknown"),
                    title=metadata.get("title", "Untitled source"),
                    text=node.node.text,
                    relevance_score=round(node.score or 0.0, 2),
                )
            )
        return chunks

    def _retrieve_with_keyword_scoring(
        self,
        plan: MachineReadablePlan,
        target_role: str,
        top_k: int,
    ) -> List[ContextChunk]:
        query_terms = set(term.lower() for term in self._build_query_terms(plan, target_role))
        scored_chunks: List[ContextChunk] = []

        for document in self._documents:
            haystack = f"{document['title']} {document['text']}".lower()
            score = sum(1 for term in query_terms if term in haystack)
            if score == 0:
                continue

            scored_chunks.append(
                ContextChunk(
                    source_id=document["source_id"],
                    title=document["title"],
                    text=document["text"],
                    relevance_score=float(score),
                )
            )

        scored_chunks.sort(key=lambda chunk: (-chunk.relevance_score, chunk.title))
        return scored_chunks[:top_k]

    @staticmethod
    def _build_query_terms(plan: MachineReadablePlan, target_role: str) -> List[str]:
        course_codes = [
            course.course_code
            for semester in plan.semesters
            for course in semester.courses
        ]
        return [target_role, *course_codes]

