# Academic Advisor Agent

Academic Advisor Agent is a CCNY CS-focused advising system that turns a transcript into a deterministic semester plan and then explains that plan with grounded retrieval and LLM-generated rationale.

## V1 goals

- Keep academic planning deterministic and explainable.
- Use retrieval to support explanations, not to replace planning logic.
- Keep the codebase small enough that every module can be defended in a technical interview.

## Stack

- Frontend: Next.js, TypeScript, Tailwind CSS
- Backend: FastAPI, Pydantic
- Platform: Supabase Auth, Postgres, pgvector, Storage
- Retrieval: LlamaIndex
- Planning: custom Python rules engine

## Repository layout

- `frontend/`: Next.js application shell and advising flow UI
- `backend/`: FastAPI application, planning services, retrieval services, tests
- `docs/`: architecture, rules, API contracts, and decision log

## Development approach

The project is built in narrow slices with narrative commits. Each subsystem should be understandable on its own:

- what inputs it accepts
- what outputs it returns
- what failure modes it handles
- why the logic belongs in that module

## Current status

This repository contains the V1 scaffold, backend domain logic, and frontend shell needed to continue implementation incrementally.

