# Decision Log

## 2026-04-07: Use Supabase Auth instead of Better Auth

- Supabase already anchors the data platform in V1.
- A single auth provider keeps the architecture smaller and easier to defend.
- FastAPI and the frontend can both integrate with Supabase-backed identities without adding a second auth boundary.

## 2026-04-07: Keep planning deterministic

- Graduation requirements and prerequisites are hard constraints.
- The machine-readable plan must be correct even if the LLM is unavailable.
- This keeps the system explainable in code reviews and interviews.

## 2026-04-07: Keep LlamaIndex only in the retrieval layer

- The project still gets explicit RAG tooling experience.
- Retrieval stays isolated from planning logic.
- If the retrieval stack changes later, the planner does not need to change.

## 2026-04-07: Support one known transcript format in V1

- Transcript parsing is the highest-ingestion risk.
- A narrow, explicit format plus user review is more defensible than claiming broad transcript support too early.

## 2026-04-07: Use a simple repo layout

- `frontend/`, `backend/`, and `docs/` is enough for V1.
- This avoids a monorepo story that adds structure without clear need yet.

