#!/usr/bin/env python3
"""Publish aggregate, non-source Kausen Mind scratch-run metrics locally."""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / ".kausen-local" / "learning" / "scratch-runs"
OUTPUT = ROOT / "docs" / "kausen" / "research" / "RESULTS_LEDGER.md"


def number(value: object, name: str, minimum: float = 0.0, maximum: float = math.inf) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"invalid aggregate metric: {name}")
    result = float(value)
    if not math.isfinite(result) or not minimum <= result <= maximum:
        raise ValueError(f"out-of-range aggregate metric: {name}")
    return result


def completed_reports() -> list[dict]:
    reports = []
    if not RUNS.exists():
        return reports
    for path in RUNS.glob("*/run.json"):
        if path.is_symlink() or path.parent.is_symlink():
            continue
        report = json.loads(path.read_text(encoding="utf-8"))
        if report.get("status") != "completed-research-candidate":
            continue
        digest = report.get("datasetId")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("completed run has an invalid dataset digest")
        if (report.get("networkUpload") is not False
                or report.get("baseModel") is not None
                or report.get("engineeringQualityVerified") is not False
                or report.get("training", {}).get("automaticPromotion") is not False):
            raise ValueError("completed run has unsupported research status")
        reports.append(report)
    return sorted(reports, key=lambda r: (str(r.get("completedAt", "")), r["datasetId"]))


def render(reports: list[dict]) -> str:
    lines = [
        "# Kausen Mind research results ledger",
        "",
        "Aggregate metrics from completed local, randomly initialized BPE code-completion runs.",
        "This ledger contains no source text, repository names, prompts, generated text, or weights.",
        "",
        "Validation selects a checkpoint; held-out test is evaluated after selection.",
        "Different dataset cohorts are not a fixed benchmark, so their scores do not establish progress across cohorts.",
        "Code-completion scores do not establish executable coding ability or readiness for Crew or Sonar.",
        "",
    ]
    if not reports:
        lines += ["No completed research runs are available.", ""]
        return "\n".join(lines)

    cohorts: dict[str, str] = {}
    lines += [
        "| Run | Dataset cohort | Code records (train/valid/test) | Steps | Initial validation NLL/byte | Best validation NLL/byte | Validation top-1 | Held-out test NLL/byte | Test top-1 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for index, report in enumerate(reports, 1):
        digest = report["datasetId"]
        cohort = cohorts.setdefault(digest, f"{len(cohorts) + 1}")
        counts = report["codeRecords"]
        counts_text = "/".join(str(int(number(counts[key], f"codeRecords.{key}"))) for key in ("train", "valid", "test"))
        initial = report["initialValidation"]
        best = report["bestValidation"]
        test = report["heldoutCodeCompletion"]
        steps = int(number(report["totalSteps"], "totalSteps"))
        initial_nll = number(initial["nllPerByte"], "initialValidation.nllPerByte")
        best_nll = number(best["nllPerByte"], "bestValidation.nllPerByte")
        valid_acc = number(best["top1TokenAccuracy"], "bestValidation.top1TokenAccuracy", maximum=1)
        test_nll = number(test["nllPerByte"], "heldoutCodeCompletion.nllPerByte")
        test_acc = number(test["top1TokenAccuracy"], "heldoutCodeCompletion.top1TokenAccuracy", maximum=1)
        lines.append(
            f"| {index} | {cohort} | {counts_text} | {steps} | {initial_nll:.3f} | "
            f"{best_nll:.3f} | {valid_acc:.2%} | {test_nll:.3f} | {test_acc:.2%} |"
        )
    lines += [
        "",
        "## Memorization diagnostics",
        "",
        "| Run | Exact train/test record matches | Test target 32-byte overlap with train | Generated 32-byte overlap with train | Exact 24-token generations |",
        "|---|---:|---:|---:|---:|",
    ]
    for index, report in enumerate(reports, 1):
        data = report["memorizationDiagnostics"]
        exact = int(number(data["trainTestExactRecordMatches"], "trainTestExactRecordMatches"))
        target = number(data["testTarget32ByteWindowOverlapRate"], "testTarget32ByteWindowOverlapRate", maximum=1)
        generated = number(data["generated32ByteWindowTrainOverlapRate"], "generated32ByteWindowTrainOverlapRate", maximum=1)
        cases = int(number(data["generatedCases"], "generatedCases"))
        exact_rate = number(data["generatedExact24TokenMatchRate"], "generatedExact24TokenMatchRate", maximum=1)
        lines.append(f"| {index} | {exact} | {target:.2%} | {generated:.2%} | {exact_rate * cases:.0f}/{cases} |")
    lines += [
        "",
        "Overlap checks use sampled windows and generations; they are not a privacy or rights guarantee.",
        "All listed runs remain research candidates. No promotion or product integration is implied.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    content = render(completed_reports())
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix(".md.tmp")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, OUTPUT)
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
