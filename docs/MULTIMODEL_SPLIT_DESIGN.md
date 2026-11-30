# Forecast/audit separation

Current ABC workflow publishes early forecast artifact, archives immutable forecasts, then runs historical ABC/SHADOW audit and uploads complete artifact. OddsPapi workflow_run requires overall success. Panel selector requires successful ABC run and exact complete artifact, and independent OddsPapi rolling audit. Do not weaken these checks or simply accept cancelled runs.

## Migration
1. The forecast candidate writes its existing forecast artifact and freezes the snapshots. After the archive push it captures the exact run/attempt, Warsaw forecast day, forecast and audit cutoffs, engine/archive/freeze commits, verified results/events, observation manifest, and SHA-256 of each frozen snapshot. SHADOW remains optional at the forecast boundary.
2. The audit candidate requires a successful forecast attempt on `main`. It checks the handoff file set and hashes, verifies the freeze commit has the checked-out archive as its only parent, and checks the added snapshots against their hashes and original cutoff. Historical settlement reads the pre-write archive and uses the pinned engine and captured evidence. The audit artifact includes both audit reports, the audit PDF, the source manifest and settlement inputs for the panel, and `split_audit_source.json` for provenance.
3. Change OddsPapi trigger only after new forecast workflow is validated; retain successful main run, same Warsaw day, exact queue, six-hour freshness, future fixture and quota checks. Never enable both paid triggers simultaneously.
4. Version panel source contract: forecast artifact plus independent ABC/SHADOW audit artifact and existing odds audit. Preserve exact queue bytes, run attempt identity, audit freshness, rollback and private publication. Keep old reader until new reader passes replay.
5. Run `python -m unittest discover -s tests -p test_mm_split_handoff.py -v` for the offline producer/consumer checks. During archived replay compare forecast bytes, settlement reports, PDF text, and source identity. Test duplicate triggers and failure propagation when integrating the new consumers.
6. Cutover only after tests, with rollback to original workflows and no duplicate paid cycle. Existing main workflow has push-path trigger: do not merge workflow edits casually.

Both candidates are inert. Keep panel publication gated on a successful independent audit for the exact forecast attempt when migrating the consumers.
