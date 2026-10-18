# KAUSEN MIND — Engineering Intelligence SLM roadmap

**Vision:** Over time, Kausen learns reusable engineering judgment from *legally permitted, privacy-safe, verified* software-development outcomes. Models are only one layer: deterministic analyzers, a versioned architecture graph, sandbox tests and external memory provide grounding.

**Now:** build the automatic local collection and governance path, then establish reproducible evaluation before training. The user's request authorizes an autonomous local learning loop, subject to per-repository rights, privacy, and resource policies in `docs/kausen/AUTONOMOUS_FLYWHEEL.md`.

**Early:** implement a consent-aware dataset curator and candidate-example queue. Store both real bugs and correct non-bug rejections, proof replay results, impact paths, and validated fixes; quarantine anything uncertain or uncleared. Eligible batches may train automatically only after configured count/resource thresholds and frozen evaluations are in place.

**Next:** experiment with small licensed code-model adapters for finding validity, dependency ranking, test selection or fix ranking. Compare against a frozen, unseen-repo baseline on the actual Mac.

**Later:** distill validated capabilities into compact Kausen-branded specialists if terms/permissions permit. The weights may still derive from a third-party base model; record that explicitly.

**Research:** train tokenizer + model weights from scratch only with adequate cleared pretraining data, compute, held-out evaluations and a credible improvement hypothesis. A tiny scratch demo is for research, not production.

**North-star evaluation:** validated findings, human-approved useful findings, regression replay success, graph accuracy, false-positive rate, peak Mac memory, latency, and change/incident outcome correlation. More model calls or more synthetic examples are not themselves success.

**Controls:** rights/consent per repo, no automatic data export, no secret/PII leakage, train/test isolation, lineage for deletion requests, versioned models, automatic promotion only after deterministic quality gates, and rollback.

**Platform boundary:** Codex can operate collection, curation, local training, evaluation, and candidate promotion. Codex model weights themselves are not trainable through this product; Kausen Mind requires a separate local model and trainer. See `docs/kausen/AUTONOMOUS_FLYWHEEL.md`.

Read §9, §10, §19–21 of `KAUSEN_CODEX_BUILD_SPEC.md` for exact implementation contracts and gates.
