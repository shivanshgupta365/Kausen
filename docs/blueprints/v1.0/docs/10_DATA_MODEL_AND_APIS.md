# 10 — Data model, storage topology and proposed APIs

## Minimum logical entities

```text
Workspace 1-* Repository 1-* RepoSnapshot
Repository 1-* GraphSnapshot 1-* GraphNode/GraphEdge
RepoSnapshot 1-* ReviewRun 1-* Finding
Finding 1-* ProofPlan 1-* ProofRun
Finding 1-* PatchProposal 1-* ValidationRun
Workspace 1-* PolicyGrant / SourcePermission
Workspace 1-* FeedEvent 1-* IngestionReceipt
Workspace 1-* CrewPlan 1-* CrewTask 1-* CrewTaskRun
Workspace 1-* Incident / TraceSample / SecurityFinding
FeedEvent/ProofRun/HumanDecision 1-* CuratorCandidate
CuratorCandidate 1-* DatasetManifestEntry
DatasetManifest 1-* ModelExperiment 1-* ModelEvaluation
```

## Suggested important fields

- `Repository`: ID, local root/ref (may be redacted), scope, source permissions and owner.
- `RepoSnapshot`: immutable commit/tree digest, capture timestamp, parser versions, observed file list digest.
- `GraphEdge`: edge kind, source and target node IDs, source evidence ID, observed/inferred enum, confidence, valid-from/to snapshot.
- `Evidence`: type, content hash, data classification, producer version, repo SHA, safe artifact URI, expiry and parent evidence IDs.
- `PolicyGrant`: actor, explicit capability, resource scope, plan digest, grant/expiry and revocation status.
- `ProofRun`: base/head SHA, env image/runtime fingerprint, argv, test results, classification and logs URI (redacted).
- `Finding`: exact span, message, severity, confidence class, proof status and human disposition.
- `TrainingCandidate`: rights record, consent record, human label, proof IDs, redaction, dedup cluster and split group.
- `DatasetManifest`: manifest hash, eligibility policy version, lineage, train/dev/eval split and revocation state.
- `ModelExperiment`: base weight license, model/tokenizer ID, training script/data hash, hyperparams, checkpoint digest and eval metrics.

## Example endpoints (future interface, not existing)

```text
POST /v1/core/repo/snapshots
POST /v1/core/evidence
GET  /v1/core/evidence/{id}
POST /v1/core/policies/check
POST /v1/verdict/reviews
POST /v1/atlas/impact
POST /v1/forge/plans
POST /v1/navigator/plans
POST /v1/patch/proposals
POST /v1/sentinel/scan
POST /v1/trace/incidents/analyze
POST /v1/curator/candidates/{id}/decision
GET  /v1/feed/events?after=<cursor>
```

## Storage versioning and compatibility

- Use migration numbers, reproducible schema tests, backup and rollback strategy.
- Preserve old payloads and adapt forward with explicit migrations; unknown versions -> reject with helpful error.
- Use content digests for immutable blobs and foreign keys for lineage.
- Per-workspace encryption for secrets, tokens in system Keychain when appropriate, no direct token in JSON configs.
- Model artifact access is separate from app data and training exports.

## Deletion guarantees

Delete local references, invalidate derived dataset manifests and create an audit tombstone without personal secrets. Keep training model remediation as a separate explicit process (retrain, rollback or restrict model) because removing a record from a file does not guarantee weight-level removal.

## Query strategy

Start with indexed SQLite tables and AST/call-graph adjacency queries. Build a vector index only for qualitative retrieval gains in evaluation, and do not make it a hard prerequisite for static graph evidence.
