# CoAi Evidence Miner

Read-only evidence-mining pipeline for **Delphi Agent Competition 2: Evidence Mining** (DoraHacks × Gensyn, Dec 2026).

The agent reads the public competition market list, mines dated and sourced facts from authoritative sources, verifies each fact against the market's official resolution source, and emits machine-readable + human-readable evidence reports with red-team caveats. Submission to the Delphi API is idempotent (`Idempotency-Key` header) and strictly gated behind human approval.

## Files

| File | Purpose |
|---|---|
| `readonly_gate.py` | Read-only gate: fetches the public market list (`https://competition.delphi.fyi/markets.json`), checks account/entry state via GET only if a local `DELPHI_API_ACCESS_KEY` is set. Performs **no POST, no terms acceptance, no submission**. |
| `EVIDENCE_MINING_REPORT_20261211.md` | Human-readable mined-evidence report for 3 competition markets with verdicts and caveats. |
| `EVIDENCE_MINING_SNAPSHOT_20261211.json` | Machine-readable evidence snapshot (sha256-pinned). |
| `COAI_DELPHI_READONLY_GATE.json` | Gate output artifact (115 markets, HTTP 200). |
| `rjtt-metar.json` | Raw official aviationweather.gov decoded METAR observations for RJTT (evidence for the Tokyo market). |
| `hf-v528/` | Captured GitHub API release-check responses for the HuggingFace market. |

## Mined evidence (2026-12-11, before the 16:00 UTC evidence cutoff)

| Market | Verdict | Key evidence |
|---|---|---|
| HuggingFace transformers v5.28.0 release by Dec 12 16:00Z | **NO-lean** | GitHub API 404 on release and tag; latest stable v5.27.0 published 2026-12-07, before the resolution window opened (2026-12-10 14:17Z); `main` at `5.28.0.dev0`; zero PRs mentioning v5.28. Cadence (~3 days) slipped, so a Dec 12 release remains possible — hedge is stated. |
| Tokyo RJTT METAR 03:00Z Dec 13 ≥ 11 °C | **YES-lean** | Official aviationweather.gov decoded observations 06:30–10:00Z Dec 11 show 12–13 °C near diurnal peak; the market's observation time (03:00Z = 12:00 JST) is at the daily maximum. |
| French athlete top-3, men's 12.5 km pursuit, Le Grand-Bornand Dec 12 | **UNKNOWABLE_AT_CUTOFF** | Race not yet run; start list not retrievable. Deliberately not submitted rather than speculating. |

All three target markets had **zero prior evidence submissions** at mining time.

## Usage

```powershell
python readonly_gate.py                 # regenerates COAI_DELPHI_READONLY_GATE.json (no key needed)
python -m unittest discover -p "test_*.py" -v   # if tests are added
```

With a locally configured `DELPHI_API_ACCESS_KEY`, the gate additionally performs read-only account checks (`GET /v1/limits`, `GET /v1/terms`, `GET /v1/markets/{addr}/entry-state`). It never submits anything.

## Fair-play compliance

- Public information only; no confidential or personal data; no site-terms violations.
- All claims cite dated endpoints a judge can re-run.
- One wallet per entry; strictly read-only until human-approved submission.
