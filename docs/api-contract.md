# API Contract

## `GET /health`

Returns service status and the currently loaded program scope.

## `POST /transcripts/upload`

Accepts transcript metadata and raw file content.

Response:

- transcript identifier
- storage location
- upload status

## `POST /transcripts/{id}/parse`

Extracts text, parses transcript rows, and returns a draft transcript summary.

Response:

- parsed transcript
- validation warnings
- whether review is required

## `PUT /transcripts/{id}/review`

Accepts the reviewed transcript records and marks the transcript as confirmed.

Response:

- normalized transcript summary
- review status

## `GET /students/me/transcript-summary`

Returns the current student's normalized completed coursework, grouped for planning.

## `POST /plans/generate`

Inputs:

- transcript id
- target career path
- max credits per semester
- preferred start term

Response:

- machine-readable plan
- assumptions
- warnings
- explanation summary
- semester rationales

## `GET /plans/{id}`

Returns a saved plan for display or regeneration review.
