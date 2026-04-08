export type CareerPath = "backend" | "data" | "ml" | "general_swe";

export interface ValidationWarning {
  code: string;
  message: string;
}

export interface CompletedCourse {
  course_code: string;
  course_title: string;
  term: string;
  grade: string;
  credits: number;
}

export interface ParsedTranscript {
  student_name?: string | null;
  institution_name?: string | null;
  completed_courses: CompletedCourse[];
  validation_warnings: ValidationWarning[];
  review_required: boolean;
}

export interface TranscriptUploadResponse {
  transcript_id: string;
  filename: string;
  storage_path: string;
  upload_status: string;
}

export interface ParseTranscriptResponse {
  transcript_id: string;
  parsed_transcript: ParsedTranscript;
}

export interface ReviewTranscriptResponse {
  transcript_id: string;
  review_status: string;
  parsed_transcript: ParsedTranscript;
}

export interface PlanningRequest {
  transcript_id: string;
  target_career_path: CareerPath;
  max_credits_per_semester: number;
  preferred_start_term: "Fall" | "Spring";
}

export interface PlanWarning {
  code: string;
  message: string;
}

export interface RemainingRequirement {
  requirement_id: string;
  label: string;
  remaining_courses: string[];
  remaining_credits: number;
}

export interface SemesterCourseRecommendation {
  course_code: string;
  course_title: string;
  credits: number;
  requirement_target: string;
  career_score: number;
}

export interface SemesterPlan {
  term_label: string;
  total_credits: number;
  courses: SemesterCourseRecommendation[];
}

export interface MachineReadablePlan {
  program_id: string;
  target_career_path: CareerPath;
  total_remaining_credits: number;
  remaining_requirements: RemainingRequirement[];
  semesters: SemesterPlan[];
  assumptions: string[];
  warnings: PlanWarning[];
}

export interface ContextChunk {
  source_id: string;
  title: string;
  text: string;
  relevance_score: number;
}

export interface PlanExplanation {
  summary: string;
  semester_rationales: string[];
  cited_sources: string[];
}

export interface AdvisingPlanResponse {
  plan_id: string;
  transcript_id: string;
  machine_readable_plan: MachineReadablePlan;
  retrieved_context: ContextChunk[];
  explanation: PlanExplanation;
}

