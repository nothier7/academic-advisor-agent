# Architecture Overview

## Product goal

Academic Advisor Agent ingests a student's transcript, normalizes the completed coursework, computes a deterministic semester-by-semester plan for the CCNY CS program, and then generates grounded explanations for that plan.

## Core flow

1. Student uploads a transcript PDF.
2. Backend extracts text from a known machine-readable transcript format.
3. Parser normalizes course rows into structured records.
4. Student reviews and corrects the parsed transcript.
5. Planner computes remaining requirements, eligible courses, and semester sequencing.
6. Retrieval service gathers curriculum and career context.
7. LLM explanation service writes summaries and rationales from the machine-readable plan.

## Design boundaries

- The planner is the source of truth for courses, credits, prerequisites, and sequencing.
- Retrieval supports explanation quality and transparency.
- The explanation layer cannot modify planner output.
- Transcript review is required before plan generation.

## Runtime boundaries

### Frontend

- Handles auth-aware UI, file upload, transcript review, and plan display.
- Talks to the FastAPI backend over HTTP.

### Backend

- Exposes transcript and planning APIs.
- Owns transcript parsing, rules-based planning, retrieval orchestration, and explanation assembly.

### Supabase

- Auth for users and sessions.
- Postgres for relational data and pgvector-backed embeddings.
- Storage for transcript files and curated advising documents.

## Module boundaries

### `transcript_parser`

- Extracts text from PDFs.
- Parses transcript rows.
- Normalizes and validates academic records.

### `planner`

- Loads degree rules and course catalog data.
- Computes remaining requirements.
- Filters courses by prerequisite satisfaction.
- Builds semester sequences under explicit constraints.

### `retrieval`

- Prepares advising documents for indexing.
- Retrieves supporting context for courses and career paths.

### `advising_service`

- Orchestrates the full request.
- Combines deterministic outputs with retrieved context.
- Returns a response payload the frontend can display directly.

