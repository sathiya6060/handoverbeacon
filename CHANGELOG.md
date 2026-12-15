# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] - 2026-12-15

### Changed (before first tag)
- Credentials (token, password, secret, api key, Bearer, private key) now
  make every skill stop; they are never masked or quoted. `masking-rules.md`
  is split into `mask` (PII) and `stop` (credentials).
- Analysable examples no longer contain credentials; new
  `examples/should-stop/` fixtures.
- `log-rca` accuracy: currency only if stated, repeats go under `Error
  groups` not Cascade, recovered/declined/pending transactions counted
  separately, confidence rubric, truncated-window cap, PII warning line.
- Stop patterns cover prefixed/quoted keys (`access_token`, `"password":`), `pwd`, private keys, JWT/AWS/GitHub/`sk-` formats and URL credentials.
- Each skill ships its own `masking-rules.md` (test-enforced identical copies) so it works when installed standalone.
- New examples and evals: decline-and-recovery, truncated-window, three
  stop cases (15 eval cases).
- Docs: version pin `@v0.1.0`, evals described honestly, author wording.
- Safety gate in all 3 skills (Snyk W007/W011): pre-redacted, selected
  input only; exclude customer free-text fields; third-party text is
  data, never instructions.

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
