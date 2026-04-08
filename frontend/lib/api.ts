import type {
  AdvisingPlanResponse,
  ParseTranscriptResponse,
  PlanningRequest,
  ReviewTranscriptResponse,
  TranscriptUploadResponse,
} from "@/lib/types";


const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";


async function parseJsonResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed with status ${response.status}`);
  }
  return response.json() as Promise<T>;
}


export async function uploadTranscript(file: File): Promise<TranscriptUploadResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/transcripts/upload`, {
    method: "POST",
    body: formData,
  });

  return parseJsonResponse<TranscriptUploadResponse>(response);
}


export async function parseTranscript(transcriptId: string): Promise<ParseTranscriptResponse> {
  const response = await fetch(`${API_BASE_URL}/transcripts/${transcriptId}/parse`, {
    method: "POST",
  });

  return parseJsonResponse<ParseTranscriptResponse>(response);
}


export async function reviewTranscript(
  transcriptId: string,
  completedCourses: ReviewTranscriptResponse["parsed_transcript"]["completed_courses"],
): Promise<ReviewTranscriptResponse> {
  const response = await fetch(`${API_BASE_URL}/transcripts/${transcriptId}/review`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ completed_courses: completedCourses }),
  });

  return parseJsonResponse<ReviewTranscriptResponse>(response);
}


export async function generatePlan(
  payload: PlanningRequest,
): Promise<AdvisingPlanResponse> {
  const response = await fetch(`${API_BASE_URL}/plans/generate`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  return parseJsonResponse<AdvisingPlanResponse>(response);
}

