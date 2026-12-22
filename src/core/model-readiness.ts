import { readFileSync, statSync } from "node:fs";

export type ModelTask = "crew_decision" | "speech_analysis";
export interface ModelReadiness {
  status: "not_configured" | "invalid_report" | "incompatible" | "unverified";
  task: ModelTask;
  inferenceUsed: false;
  reason: string;
}

// A research run report is evidence of an experiment, never an authorization
// to route a decision or an audio recording through its weights.
export function inspectModelReadiness(task: ModelTask, reportPath = process.env.KAUSEN_MIND_RUN_REPORT): ModelReadiness {
  const result = (status: ModelReadiness["status"], reason: string): ModelReadiness =>
    ({ status, task, inferenceUsed: false, reason });
  if (!reportPath) return result("not_configured", "No Kausen Mind run report was selected");
  try {
    if (statSync(reportPath).size > 1_000_000) return result("invalid_report", "Run report exceeds the size limit");
    const report: unknown = JSON.parse(readFileSync(reportPath, "utf8"));
    if (!report || typeof report !== "object" || Array.isArray(report)) return result("invalid_report", "Run report must be an object");
    const record = report as Record<string, unknown>;
    if (typeof record.objective !== "string" || typeof record.status !== "string") return result("invalid_report", "Run report lacks an objective or status");
    if (/code completion|code continuation|next.byte|source.language/i.test(record.objective))
      return result("incompatible", "Code completion is not a validated Crew decision or speech analysis task");
    if (task === "crew_decision" && /speech|audio|voice/i.test(record.objective))
      return result("incompatible", "A speech objective is not a Crew decision task");
    if (task === "speech_analysis" && /finding|review|code|engineering/i.test(record.objective))
      return result("incompatible", "An engineering review objective is not a speech analysis task");
    return result("unverified", "No task-specific held-out validation, approved promotion, or runtime adapter is recorded");
  } catch {
    return result("invalid_report", "Run report could not be read or parsed");
  }
}
