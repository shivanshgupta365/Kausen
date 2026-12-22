# Kausen plugin learning boundary

The root workspace instructions apply throughout this plugin. Before any learning work, read `../../docs/kausen/TRAINING_QUARANTINE_POLICY.md`.

**Minimum 36-hour quarantine for every training source, with no manual, resume, public-data or model-family exemption.** Source snapshots age from `capturedAt`; review and adjudication events must each complete the hold. Use `hooks/quarantine_policy.py`; invalid or timezone-free timestamps must fail closed. Never backdate real data. Expiry does not authorize training: preserve current consent, rights, claim/privacy/lineage gates, exclusions and pauses. Do not enable capture or training as part of enforcing this rule.

Keep the SessionStart reminder present even with zero captures or paused processing. Changes here do not automatically update installed plugin caches or existing chats; report source verification separately from host delivery.
