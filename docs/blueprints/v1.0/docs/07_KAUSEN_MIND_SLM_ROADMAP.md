# 07 — Kausen Mind: from engineering software to proprietary specialist SLMs

## Critical distinctions

Kausen can **own engineering intelligence software today** without owning all model weights. There are four materially different steps:

- **Model routing/prompting:** use existing appropriately licensed local or explicitly approved external models; Kausen owns the workflow, retrieval and evidence.
- **Fine-tuning:** adapt someone else's pretrained open weights (respect model and data licenses), with Kausen-owned adapter/checkpoint artifacts subject to terms.
- **Distillation:** train a smaller student to imitate permitted teacher behavior *on independently verified examples* and evaluate independently; teacher use/license restrictions apply.
- **From-scratch training:** initialize tokenizer/model parameters and weights from zero on sufficiently large licensed corpora; an ambitious research effort, not an outcome of collecting a few PRs.

## Model family: provisional specialist tasks

| Candidate model | Narrow task | Non-model fallback | Earliest dependency |
|---|---|---|---|
| Mind-Review | Rank findings, classify likely actionability | static rules + review evidence | Verdict data & frozen labels |
| Mind-Graph | Rank edge candidates and summarize impact paths | AST + contract graph traversal | Atlas graph labels |
| Mind-Proof | Select tests / propose minimal reproducer | deterministic test selector | Forge safety and proof corpus |
| Mind-Plan | Break bounded tasks into acyclic subtasks | template/rule planner | Navigator acceptance data |
| Mind-Fix | Rank candidate patches | static edit templates + Forge validation | Patch outcomes |
| Mind-Sec | Rank credible security risk | static policies/advisory metadata | Sentinel reviewed findings |
| Mind-Trace | Rank incident hypotheses | release/error correlation | Trace verified incident labels |

One compact shared backbone with task heads may outperform many separate SLMs in maintenance cost. Benchmark rather than assuming one model per Crew role.

## M0 — Deterministic and evaluation-first baseline

Implement data model, hashes, policy, retrieval and test/eval harness. Run software even with no language model. Catalog explicitly permitted reference sources, local engineering fixtures and reviewer corrections. Establish frozen holdout sets and non-regression requirements **before** training anything.

## M1 — Data quality and optional local inference

Add tiny local classification/reranking experiments in a gated development environment. Verify Mac architecture and memory; Apple Silicon may support MLX-like backends, but do not assume they are installed or appropriate. Intel Mac may use CPU inference. Track token throughput, energy/peak RSS, latency and data-transfer path.

## M2 — Fine-tune a specialist using legally compatible weights

Prerequisites: source-level permission and licenses, reviewed provenance, non-trivial representative corpus, train/dev/test partition, baseline model ID/license, reproducible training script and compute budget. Start with **one narrow task**, such as deduplicating/triaging findings or ranking tests. Store hyperparameters, tokenizer revision, data hashes and eval. Compare against the same untuned base model and deterministic baseline. Roll back if worse.

## M3 — Distill or train compact task-specific students

Once enough high-quality *verified* examples exist, explore distillation or lightweight supervised training to a Mac-friendly specialist. Include label noise audit and teacher-output usage policy. Evaluate calibration, out-of-domain repos, unsafe prompt injection and regression cases. Use retrieval and graphs for current per-repo facts rather than memorizing changing source code in weights.

## M4 — True from-scratch SLM research (long-term, conditional)

1. Write model spec: target tasks, context size, tokenizer, code/prose/data mix, parameters, inference device and objective.
2. Determine legal data scope and data volume: licenses/permissions, attribution, opt-outs, contamination/duplication removal, holdout exclusion, toxic/secret filtering.
3. Pretrain tokenizer/weights **from initialization**; checkpoint optimizer, dataset manifest and validation loss. Training a competitive general code assistant from zero typically needs substantial compute and data, so research a **narrow SLM** first and consider off-Mac training hardware only after explicit approval.
4. Use supervised fine-tuning with verified task-specific instruction/evidence examples, optional preference optimization only if quality labels support it.
5. Benchmark for generalization, correctness, factual graph grounding, performance, energy and safety against compact baselines.
6. Ship no model until it surpasses a task-specific threshold on frozen held-out evaluation and passes provider/data compliance; maintain a deterministic or previous-model fallback.

## Data provenance schema (per training candidate)

```json
{
  "example_id": "sha256:...",
  "task": "review_actionability",
  "origin_event_ids": ["event-123"],
  "repo_fingerprint": "sha256:...",
  "content_license": "explicit_permission_record_id",
  "consent_record_id": "consent-456",
  "verified_evidence_ids": ["proof-789", "human-decision-001"],
  "label": "valid_regression",
  "reviewer_status": "approved",
  "redaction_version": "redact-v1",
  "eligible": true,
  "split_group": "repository+issue-lineage",
  "dataset_version": "candidate-only"
}
```

This is an illustrative schema, not actual data from a repository.

## Feature store vs weights

- **Static model weights:** general task patterns; slow to update, costly to retrain.
- **Per-repo searchable knowledge:** current symbols, API contracts, deployments, engineering decisions; fast and versioned.
- **Verified episodic memory:** bug reproduction, accepted patch, rejected finding; auditably corrected.

Prefer retrieval for current repository facts and training for generalizable skills. This prevents a small model from presenting stale memorized code relationships as fresh facts.

## Evaluation and deployment gates

- Rights/consent/PII/secret scans passing; traceable deletion mechanisms.
- Frozen withheld evaluation by repository lineage and time, plus adversarial prompt-injection fixtures.
- Verified improvement over current route on chosen task (precision, recall, latency and resource fit).
- Rollout via explicit opt-in shadow mode, then canary, then default only after sustained success.
- Model card with source classes, known failures, safety limits, licenses and training/eval versions.
- No claim that model becomes smarter automatically from every scraped page or self-generated answer.

## Hardware reality

Mac local development is excellent for parsing, evaluation, collection, small-model inference and certain lightweight fine-tunes; scratch pretraining feasibility depends on exact hardware, memory, data and scale. Do not force GPU training on a Mac without profiling. Record CPU/GPU architecture, unified RAM, disk space, toolchain, thermal budget, model precision, checkpoint sizes and expected training steps **before** designing experiment.

## Research questions for the future

- Can a 0.1–1B-parameter specialized student replace a larger model for finding triage without harmful precision loss?
- Are architecture graph embeddings + symbolic traversal more efficient than a language model answering raw-code questions?
- How many independently verified proof records per failure class are needed for robust test selection?
- Is a shared specialist backbone better than a family of isolated models on memory-constrained Macs?
- Can Kausen learn *calibration* and abstention more successfully than raw bug generation?

**Do not start training merely because a dataset directory exists.**
