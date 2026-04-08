"use client";

import { useState } from "react";

import {
  generatePlan,
  parseTranscript,
  reviewTranscript,
  uploadTranscript,
} from "@/lib/api";
import type {
  AdvisingPlanResponse,
  CareerPath,
  CompletedCourse,
  ParsedTranscript,
  TranscriptUploadResponse,
} from "@/lib/types";


const careerPathOptions: { value: CareerPath; label: string }[] = [
  { value: "backend", label: "Backend Engineer" },
  { value: "data", label: "Data / Analytics" },
  { value: "ml", label: "Machine Learning" },
  { value: "general_swe", label: "General SWE" },
];


export function AdvisorWorkbench() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadResult, setUploadResult] = useState<TranscriptUploadResponse | null>(null);
  const [parsedTranscript, setParsedTranscript] = useState<ParsedTranscript | null>(null);
  const [plan, setPlan] = useState<AdvisingPlanResponse | null>(null);
  const [careerPath, setCareerPath] = useState<CareerPath>("backend");
  const [maxCredits, setMaxCredits] = useState(18);
  const [pendingAction, setPendingAction] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  async function handleUploadAndParse() {
    if (!selectedFile) {
      setErrorMessage("Choose a transcript file before uploading.");
      return;
    }

    setErrorMessage(null);
    setPendingAction("Uploading transcript");
    try {
      const uploaded = await uploadTranscript(selectedFile);
      setUploadResult(uploaded);

      setPendingAction("Parsing transcript");
      const parsed = await parseTranscript(uploaded.transcript_id);
      setParsedTranscript(parsed.parsed_transcript);
      setPlan(null);
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : "Upload failed.");
    } finally {
      setPendingAction(null);
    }
  }

  async function handleConfirmAndPlan() {
    if (!uploadResult || !parsedTranscript) {
      return;
    }

    setErrorMessage(null);
    setPendingAction("Confirming transcript");
    try {
      const reviewed = await reviewTranscript(
        uploadResult.transcript_id,
        parsedTranscript.completed_courses,
      );
      setParsedTranscript(reviewed.parsed_transcript);

      setPendingAction("Generating plan");
      const generatedPlan = await generatePlan({
        transcript_id: uploadResult.transcript_id,
        target_career_path: careerPath,
        max_credits_per_semester: maxCredits,
        preferred_start_term: "Fall",
      });
      setPlan(generatedPlan);
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : "Planning failed.");
    } finally {
      setPendingAction(null);
    }
  }

  function updateCourse(
    index: number,
    key: keyof CompletedCourse,
    value: string,
  ) {
    setParsedTranscript((current) => {
      if (!current) {
        return current;
      }

      const nextCourses = [...current.completed_courses];
      const currentCourse = nextCourses[index];
      nextCourses[index] = {
        ...currentCourse,
        [key]: key === "credits" ? Number(value) : value,
      };

      return { ...current, completed_courses: nextCourses };
    });
  }

  return (
    <div className="mx-auto flex min-h-screen w-full max-w-7xl flex-col gap-8 px-6 py-10 lg:px-10">
      <header className="grid gap-4 rounded-[2rem] border border-white/70 bg-white/70 p-8 shadow-card backdrop-blur lg:grid-cols-[1.2fr_0.8fr]">
        <div className="space-y-4">
          <p className="text-sm uppercase tracking-[0.28em] text-slateblue">
            CCNY CS Advising System
          </p>
          <h1 className="font-display text-4xl leading-tight text-ink sm:text-5xl">
            Deterministic planning first, grounded explanations second.
          </h1>
          <p className="max-w-2xl text-base leading-7 text-ink/75">
            This workbench is designed to keep the academic logic transparent.
            Upload a transcript, review the normalized coursework, and generate
            a semester plan whose explanations are backed by retrieved advising
            context rather than hidden model decisions.
          </p>
        </div>
        <div className="rounded-[1.75rem] bg-ink p-6 text-parchment">
          <p className="text-sm uppercase tracking-[0.2em] text-parchment/70">
            Why this matters
          </p>
          <ul className="mt-4 space-y-3 text-sm leading-6">
            <li>The planner remains the source of truth for requirements and prerequisites.</li>
            <li>LlamaIndex only supports retrieval and explanation grounding.</li>
            <li>The transcript review step prevents silent planning mistakes.</li>
          </ul>
        </div>
      </header>

      <main className="grid gap-8 lg:grid-cols-[0.95fr_1.05fr]">
        <section className="space-y-6 rounded-[2rem] border border-white/70 bg-white/75 p-6 shadow-card backdrop-blur">
          <div>
            <h2 className="font-display text-2xl text-ink">1. Upload and parse</h2>
            <p className="mt-2 text-sm leading-6 text-ink/70">
              V1 supports one known machine-readable transcript format. The upload
              is intentionally narrow so the parser stays explainable.
            </p>
          </div>

          <label className="block rounded-[1.5rem] border border-dashed border-slateblue/40 bg-slateblue/5 p-5">
            <span className="mb-3 block text-sm font-medium text-ink">Transcript PDF</span>
            <input
              type="file"
              accept=".pdf,.txt"
              onChange={(event) => setSelectedFile(event.target.files?.[0] ?? null)}
              className="block w-full text-sm text-ink"
            />
          </label>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="space-y-2">
              <span className="text-sm font-medium text-ink">Career path</span>
              <select
                value={careerPath}
                onChange={(event) => setCareerPath(event.target.value as CareerPath)}
                className="w-full rounded-2xl border border-ink/10 bg-white px-4 py-3 text-sm"
              >
                {careerPathOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </label>

            <label className="space-y-2">
              <span className="text-sm font-medium text-ink">Max credits / semester</span>
              <input
                type="number"
                min={6}
                max={18}
                value={maxCredits}
                onChange={(event) => setMaxCredits(Number(event.target.value))}
                className="w-full rounded-2xl border border-ink/10 bg-white px-4 py-3 text-sm"
              />
            </label>
          </div>

          <button
            type="button"
            onClick={handleUploadAndParse}
            disabled={!selectedFile || pendingAction !== null}
            className="rounded-full bg-ochre px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#b45f23] disabled:cursor-not-allowed disabled:bg-ochre/50"
          >
            {pendingAction === "Uploading transcript" || pendingAction === "Parsing transcript"
              ? pendingAction
              : "Upload transcript"}
          </button>

          {uploadResult ? (
            <div className="rounded-[1.5rem] bg-parchment p-4 text-sm text-ink/80">
              Uploaded <strong>{uploadResult.filename}</strong> to{" "}
              <code className="rounded bg-white/80 px-2 py-1">{uploadResult.storage_path}</code>
            </div>
          ) : null}

          {errorMessage ? (
            <div className="rounded-[1.5rem] border border-red-200 bg-red-50 p-4 text-sm text-red-700">
              {errorMessage}
            </div>
          ) : null}
        </section>

        <section className="space-y-6 rounded-[2rem] border border-white/70 bg-white/75 p-6 shadow-card backdrop-blur">
          <div>
            <h2 className="font-display text-2xl text-ink">2. Review normalized transcript</h2>
            <p className="mt-2 text-sm leading-6 text-ink/70">
              The parser returns structured course rows, but the student confirms them before
              planning. This keeps bad extraction from becoming bad advising.
            </p>
          </div>

          {parsedTranscript ? (
            <div className="space-y-4">
              {parsedTranscript.validation_warnings.length > 0 ? (
                <div className="rounded-[1.5rem] border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
                  {parsedTranscript.validation_warnings.map((warning) => (
                    <p key={`${warning.code}-${warning.message}`}>{warning.message}</p>
                  ))}
                </div>
              ) : null}

              <div className="space-y-3">
                {parsedTranscript.completed_courses.map((course, index) => (
                  <div
                    key={`${course.course_code}-${course.term}-${index}`}
                    className="grid gap-3 rounded-[1.5rem] border border-ink/10 bg-white p-4 md:grid-cols-5"
                  >
                    <input
                      value={course.course_code}
                      onChange={(event) => updateCourse(index, "course_code", event.target.value)}
                      className="rounded-2xl border border-ink/10 px-3 py-2 text-sm"
                    />
                    <input
                      value={course.course_title}
                      onChange={(event) => updateCourse(index, "course_title", event.target.value)}
                      className="rounded-2xl border border-ink/10 px-3 py-2 text-sm md:col-span-2"
                    />
                    <input
                      value={course.term}
                      onChange={(event) => updateCourse(index, "term", event.target.value)}
                      className="rounded-2xl border border-ink/10 px-3 py-2 text-sm"
                    />
                    <div className="grid grid-cols-2 gap-3">
                      <input
                        value={course.grade}
                        onChange={(event) => updateCourse(index, "grade", event.target.value)}
                        className="rounded-2xl border border-ink/10 px-3 py-2 text-sm"
                      />
                      <input
                        type="number"
                        step="0.5"
                        value={course.credits}
                        onChange={(event) => updateCourse(index, "credits", event.target.value)}
                        className="rounded-2xl border border-ink/10 px-3 py-2 text-sm"
                      />
                    </div>
                  </div>
                ))}
              </div>

              <button
                type="button"
                onClick={handleConfirmAndPlan}
                disabled={pendingAction !== null}
                className="rounded-full bg-pine px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#20392e] disabled:cursor-not-allowed disabled:bg-pine/50"
              >
                {pendingAction === "Confirming transcript" || pendingAction === "Generating plan"
                  ? pendingAction
                  : "Confirm transcript and generate plan"}
              </button>
            </div>
          ) : (
            <div className="rounded-[1.5rem] border border-dashed border-ink/15 bg-white/40 p-6 text-sm text-ink/60">
              Parsed courses will appear here after upload.
            </div>
          )}
        </section>
      </main>

      <section className="grid gap-8 lg:grid-cols-[1fr_0.92fr]">
        <div className="space-y-6 rounded-[2rem] border border-white/70 bg-white/75 p-6 shadow-card backdrop-blur">
          <div>
            <h2 className="font-display text-2xl text-ink">3. Machine-readable plan</h2>
            <p className="mt-2 text-sm leading-6 text-ink/70">
              This section reflects the planner output directly: semesters, requirement coverage,
              warnings, and assumptions.
            </p>
          </div>

          {plan ? (
            <div className="space-y-5">
              <div className="grid gap-4 sm:grid-cols-3">
                <MetricCard label="Program" value={plan.machine_readable_plan.program_id} />
                <MetricCard
                  label="Remaining credits"
                  value={plan.machine_readable_plan.total_remaining_credits.toString()}
                />
                <MetricCard
                  label="Career path"
                  value={plan.machine_readable_plan.target_career_path}
                />
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                {plan.machine_readable_plan.semesters.map((semester) => (
                  <div key={semester.term_label} className="rounded-[1.5rem] bg-parchment p-5">
                    <div className="flex items-center justify-between gap-3">
                      <h3 className="font-display text-xl text-ink">{semester.term_label}</h3>
                      <span className="rounded-full bg-white px-3 py-1 text-xs font-semibold uppercase tracking-[0.18em] text-slateblue">
                        {semester.total_credits} credits
                      </span>
                    </div>
                    <div className="mt-4 space-y-3">
                      {semester.courses.map((course) => (
                        <div key={course.course_code} className="rounded-2xl bg-white px-4 py-3">
                          <div className="flex items-center justify-between gap-3">
                            <strong>{course.course_code}</strong>
                            <span className="text-xs uppercase tracking-[0.16em] text-ink/50">
                              {course.requirement_target}
                            </span>
                          </div>
                          <p className="mt-1 text-sm text-ink/75">{course.course_title}</p>
                          <p className="mt-2 text-xs text-ink/50">
                            Career score: {course.career_score.toFixed(2)}
                          </p>
                        </div>
                      ))}
                    </div>
                  </div>
                ))}
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div className="rounded-[1.5rem] bg-white p-5">
                  <h3 className="font-display text-xl text-ink">Assumptions</h3>
                  <ul className="mt-3 space-y-2 text-sm leading-6 text-ink/75">
                    {plan.machine_readable_plan.assumptions.map((assumption) => (
                      <li key={assumption}>{assumption}</li>
                    ))}
                  </ul>
                </div>
                <div className="rounded-[1.5rem] bg-white p-5">
                  <h3 className="font-display text-xl text-ink">Warnings</h3>
                  <ul className="mt-3 space-y-2 text-sm leading-6 text-ink/75">
                    {plan.machine_readable_plan.warnings.length > 0 ? (
                      plan.machine_readable_plan.warnings.map((warning) => (
                        <li key={`${warning.code}-${warning.message}`}>{warning.message}</li>
                      ))
                    ) : (
                      <li>No planner warnings were raised.</li>
                    )}
                  </ul>
                </div>
              </div>
            </div>
          ) : (
            <div className="rounded-[1.5rem] border border-dashed border-ink/15 bg-white/40 p-6 text-sm text-ink/60">
              The deterministic planner output will appear here after transcript review.
            </div>
          )}
        </div>

        <div className="space-y-6 rounded-[2rem] border border-white/70 bg-ink p-6 text-parchment shadow-card">
          <div>
            <h2 className="font-display text-2xl">4. Grounded explanation layer</h2>
            <p className="mt-2 text-sm leading-6 text-parchment/75">
              Retrieval adds context for explanation quality, but it never gets to change the plan.
            </p>
          </div>

          {plan ? (
            <div className="space-y-5">
              <div className="rounded-[1.5rem] bg-white/8 p-5">
                <h3 className="text-sm uppercase tracking-[0.2em] text-parchment/70">Summary</h3>
                <p className="mt-3 text-sm leading-7">{plan.explanation.summary}</p>
              </div>

              <div className="rounded-[1.5rem] bg-white/8 p-5">
                <h3 className="text-sm uppercase tracking-[0.2em] text-parchment/70">
                  Semester rationales
                </h3>
                <div className="mt-3 space-y-3 text-sm leading-7">
                  {plan.explanation.semester_rationales.map((rationale, index) => (
                    <p key={`${index}-${rationale}`}>{rationale}</p>
                  ))}
                </div>
              </div>

              <div className="rounded-[1.5rem] bg-white/8 p-5">
                <h3 className="text-sm uppercase tracking-[0.2em] text-parchment/70">
                  Retrieved sources
                </h3>
                <div className="mt-3 space-y-3">
                  {plan.retrieved_context.map((chunk) => (
                    <div key={chunk.source_id} className="rounded-2xl bg-black/10 p-4">
                      <div className="flex items-center justify-between gap-3">
                        <strong>{chunk.title}</strong>
                        <span className="text-xs uppercase tracking-[0.16em] text-parchment/60">
                          score {chunk.relevance_score.toFixed(2)}
                        </span>
                      </div>
                      <p className="mt-2 text-sm leading-6 text-parchment/80">{chunk.text}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="rounded-[1.5rem] border border-white/10 bg-white/5 p-6 text-sm text-parchment/70">
              After planning, this panel will show grounded summary text and the retrieved context
              used to produce it.
            </div>
          )}
        </div>
      </section>
    </div>
  );
}


function MetricCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-[1.5rem] bg-parchment p-4">
      <p className="text-xs uppercase tracking-[0.18em] text-ink/50">{label}</p>
      <p className="mt-3 font-display text-2xl text-ink">{value}</p>
    </div>
  );
}
