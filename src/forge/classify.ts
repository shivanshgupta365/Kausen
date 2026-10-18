/** Classifies supplied fixture observations only. It never executes repository code. */
export type FixtureOutcome = "pass" | "fail" | "unknown";
export type FixtureClassification = "confirmed_regression" | "pre_existing_failure" | "not_reproduced" | "inconclusive";

export function classifyFixtureRuns(base: FixtureOutcome, head: FixtureOutcome): { classification: FixtureClassification; evidenceOrigin: "synthetic_fixture" } {
  const classification: FixtureClassification = base === "pass" && head === "fail" ? "confirmed_regression"
    : base === "fail" && head === "fail" ? "pre_existing_failure"
    : base === "pass" && head === "pass" ? "not_reproduced"
    : "inconclusive";
  return { classification, evidenceOrigin: "synthetic_fixture" };
}
