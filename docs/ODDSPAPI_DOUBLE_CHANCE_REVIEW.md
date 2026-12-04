# Double-chance reference correction — candidate, NOT deployed

The adapter normalized overlapping 1X/X2/12 quotes as mutually exclusive events.
For proportional margin q_i=1/odds_i, each elementary outcome belongs to two
selections, so the reference is p_i=2*q_i/sum(q). This retains the existing
proportional-margin assumption, NOT evidence of calibrated market probabilities.
The implied elementary probabilities are P(1)=1-P(X2), P(X)=1-P(12), P(2)=1-P(1X).
Reject inconsistent results outside [0,1], missing sides, mixed books/periods,
player props or nonzero handicaps. Do not clip invalid values. Exclusive-market
arithmetic, original prices, model forecasts and all production pins are unchanged.

`complete_market_probabilities` is called only after catalog completeness checks.
`tests/test_oddspapi_dc_normalization.py` exercises overlap, elementary outcomes,
identity/completeness guards, impossible prices, snapshot integration, and exact
exclusive-market regression. Existing offline CI now also runs on PRs to the
adapter branch. No source collection, publication or deployment is triggered.

## Existing-data reproduction (04.12.2026)

```bash
python -m tools.dc_archive_review \
  --evidence /private/multimodel-quality-evidence \
  --attachments /private/downloaded-zips --out /private/NEW-review-directory
```

This command blocks Python sockets, verifies ZIP CRC/hash, reads immutable
`collection.json` evidence, and writes corrected DERIVED overlays into a new
exclusive directory. It does not modify downloaded ZIPs, frozen forecasts,
original overlays or outcome files. It tests snapshot normalization on ALL
601 previously verified complete triples and exact source quote/price matching.
All 601 pass sum-to-two and elementary coherence; no incoherent set in this sample.
2212 DC comparison rows corrected, 22955 non-DC rows unchanged, zero blocked
DC rows in these real sources. Artificial incoherent cases are blocked by tests.

25 ZIP sources, 24 contain an overlay; artifact 14183989728 has no overlay.
These yield 21295 eligible recorded quotes, 4379 unique quotes, 3381 settled
positions / 173 distinct fixtures using already downloaded Dec4 outcomes.
This differs from the older Dec3 production report's 23 archives/3053 positions.
Both sides of the comparison use the SAME 24 overlays and SAME outcome cutoff
2026-12-04T07:01:42Z, original pinned replay/settlement code db83245f.

| Cohort / metric | Old reference | Corrected reference |
|---|---:|---:|
| DC 50/50 positions / fixtures | 255 / 111 | 255 / 111 |
| DC 50/50 Brier | 0.241674 | 0.216056 |
| DC 50/50 Log Loss | 0.676726 | 0.623163 |
| DC 50/50 simulated ROI | -0.096157 | -0.096157 |
| All markets 50/50 Brier | 0.205805 | 0.203872 |
| All markets 50/50 Log Loss | 0.597983 | 0.593943 |
| DC agreement-filter positions / fixtures | 1 / 1 | 234 / 110 |
| All markets agreement-filter positions | 2841 | 3074 |

Model-only summary, market summaries, status counts and settled fixture IDs are
exactly identical. All-model Brier 0.204864, Log Loss 0.596449 and ROI -0.103780
remain unchanged. DC model-only Brier 0.217391, Log Loss 0.625670, ROI -0.096157.
The agreement filter now selects a different population: its metric changes
are NOT paired evidence of improved forecasts. The 50/50 improvement removes
a known reference bug; this retrospective sample is NOT independent validation
or permission to tune weights. Full before/after market/probability-band reports,
agreement tests and source manifests remain private in DC_REVIEW.json,
BASELINE_REPLAY.json and CORRECTED_REPLAY.json.

Local validation: 28 existing OddsPapi tests + 4 DC archive integration tests +
4 new normalization tests, 36 total PASS. Real-data script: 601/601 PASS.
Production promotion requires a separate approval and reviewed pin update.
This branch targets codex/oddspapi-odds-layer; it does not change main or a pin.
The authoritative MultiModel register is updated in PR #103 on the main lineage
(the adapter branch does not contain that register).
