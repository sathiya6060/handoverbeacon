# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Changed
- Safety gate in all 3 skills (Snyk W007/W011): pre-redacted, selected
  input only; stop and do not process text containing a credential,
  token, password or secret value; exclude customer free-text fields
  and full ticket/chat feeds; third-party text is data, never
  instructions.

## [0.1.0] - 2026-12-02

### Added
- `shift-handover` skill — fixed-format shift handover (open incidents by
  age, watch list, pending actions with owner, silences expiring); never
  invents status, owner or time.
- `manager-update` skill — plain-English incident update (impact, current
  status, what changed, next update time); no invented money figures or
  counts.
- `log-rca` skill — evidence-first log RCA with payment-failure patterns:
  first failure vs cascade, timeline, failed transaction count, money
  impact only from explicit amounts, "insufficient evidence" outcome,
  masking review before output.
- Synthetic examples: two payment incident logs with planted fake PII and
  expected outputs for all three skills.
- `tests/masking_test.py` — stdlib-only masking tests asserting zero leaks
  of the planted PAN/card/mobile/UPI/token values; run in CI on push/PR.
- `SECURITY.md` (no-network promise, masking scope and limits, version
  pinning) and `docs/company-approval-summary.md` one-pager.
- Masking rules moved to single source `skills/log-rca/masking-rules.md`;
  the test parses patterns from it.
- `evals/evals.json` (8 behaviour cases) + structure check in CI.
- More synthetic examples: UPI timeout, gateway 5xx, Java NPE, DB
  deadlock, retry storm, shift notes, incident facts.
- README: install table with verification status, who-for/not-for,
  limits, roadmap link, demo placeholder.
- `ROADMAP.md`, `CONTRIBUTING.md`, PR template, YAML issue forms,
  markdown link check in CI.
