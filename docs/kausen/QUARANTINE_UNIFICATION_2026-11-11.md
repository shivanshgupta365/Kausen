# Workspace quarantine consistency — 11 November 2026

Objective: make the existing 36-hour minimum visible to chats throughout Kausen and consistent across the inspected learning paths. This change does not authorize collection or training.

Inspected root/blueprint agent instructions, plugin hooks and tests, scratch/completion/task trainers, dataset lineage handling, local saved automation flags and the installed plugin copy. Historical specifications were treated as targets, not implementation evidence.

Changes:

- Added one canonical policy and root/nested agent instructions, README/skill references and an unconditional policy reminder on handled SessionStart events, including paused processing and zero captures.
- Centralized the duration and strict timezone-aware age predicate. Source preparation, feedback, scratch/completion authority and task eligibility use it. The existing adapter worker rechecks source age; the direct legacy helper now gates its launch before importing MLX.
- Fixed task eligibility using the older of review/adjudication timestamps: both must now independently mature. Fresh captures cannot inherit an older quarantine-window start.
- Refreshed five files in the installed plugin after checking its four existing files against pre-change Git HEAD; backed up originals and recorded checksums locally. No divergent installed edits were overwritten.

Verification: `python3 -m unittest discover -s plugins/kausen-codex/tests -v` passed 22 tests before changes and 29 afterward. Added isolated tests cover exact age boundary, invalid/future/naive timestamps, fresh adjudications, staging, direct-helper policy and paused/empty startup reminders. Scratch authority was exercised directly from its actual function AST without loading MLX. Python syntax parsing and `git diff --check` passed. An installed-hook subprocess with a temporary paused data directory emitted the rule, exited successfully and made zero data writes.

Boundaries: no model training, collection jobs, real-data timestamp changes, saved authorization changes, uploads, commits or pushes were performed by this task. Separate concurrent Crew/model-readiness edits were left untouched. Existing chats retain their earlier context; the repository instructions and installed hook cannot retroactively rewrite it. Host delivery to a fresh chat is not yet verified, and reinstalling the plugin may replace the local cache refresh. Next smallest check: observe the reminder in a newly opened Kausen chat without enabling processing.
