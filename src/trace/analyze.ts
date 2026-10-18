import { readFileSync, statSync } from "node:fs";
import { openRepository, resolveCommit } from "../core/git.js";

interface TelemetryRecord { timestamp: string; releaseSha: string; service: string; errorCode: string }
export interface TraceResult {
  schema: "kausen.trace.analysis.v1";
  source: "explicit_local_file";
  records: number;
  window: { first: string; last: string } | null;
  releases: Array<{ sha: string; count: number; errorCodes: Array<{ code: string; count: number }> }>;
  correlation: "release_matches_selected_commit" | "unknown";
  conclusion: "temporal_correlation_only";
  warnings: string[];
}

export function analyzeTrace(inputPath: string, repoPath?: string, commitRef?: string): TraceResult {
  const size = statSync(inputPath).size;
  if (size > 1_000_000) throw new Error("Trace input exceeds 1 MB");
  const lines = readFileSync(inputPath, "utf8").split("\n").filter(Boolean);
  if (lines.length > 10_000) throw new Error("Trace input exceeds 10,000 events");
  const records: TelemetryRecord[] = [];
  for (const line of lines) {
    let item: unknown;
    try { item = JSON.parse(line); } catch { throw new Error("Trace input contains invalid JSON"); }
    if (!item || typeof item !== "object" || Array.isArray(item)) throw new Error("Trace event must be structured metadata");
    const value = item as Record<string, unknown>;
    if (Object.keys(value).sort().join(",") !== "errorCode,releaseSha,service,timestamp") throw new Error("Trace event contains unsupported or sensitive fields");
    if (typeof value.timestamp !== "string" || !/^\d{4}-\d\d-\d\dT.*(?:Z|[+-]\d\d:\d\d)$/.test(value.timestamp) || !Number.isFinite(Date.parse(value.timestamp)) ||
        typeof value.releaseSha !== "string" || !/^[0-9a-f]{40}(?:[0-9a-f]{24})?$/.test(value.releaseSha) ||
        typeof value.service !== "string" || !/^[A-Za-z][A-Za-z0-9_.-]{0,63}$/.test(value.service) ||
        typeof value.errorCode !== "string" || !/^[A-Z][A-Z0-9_]{0,63}$/.test(value.errorCode)) {
      throw new Error("Trace event metadata is invalid");
    }
    records.push(value as unknown as TelemetryRecord);
  }
  const byRelease = new Map<string, Map<string, number>>();
  for (const record of records) {
    const errors = byRelease.get(record.releaseSha) ?? new Map<string, number>();
    errors.set(record.errorCode, (errors.get(record.errorCode) ?? 0) + 1);
    byRelease.set(record.releaseSha, errors);
  }
  const releases = [...byRelease.entries()].sort(([a], [b]) => a.localeCompare(b)).map(([sha, errors]) => ({
    sha, count: [...errors.values()].reduce((sum, n) => sum + n, 0),
    errorCodes: [...errors.entries()].sort(([a], [b]) => a.localeCompare(b)).map(([code, count]) => ({ code, count })),
  }));
  const selected = repoPath ? resolveCommit(openRepository(repoPath), commitRef ?? "HEAD") : null;
  const timestamps = records.map((item) => new Date(item.timestamp).toISOString()).sort();
  return {
    schema: "kausen.trace.analysis.v1", source: "explicit_local_file", records: records.length,
    window: timestamps.length ? { first: timestamps[0], last: timestamps[timestamps.length - 1] } : null,
    releases, correlation: selected && byRelease.has(selected) ? "release_matches_selected_commit" : "unknown",
    conclusion: "temporal_correlation_only",
    warnings: records.length ? ["Sampled input cannot establish total error rates or causality"] : ["No events supplied"],
  };
}
