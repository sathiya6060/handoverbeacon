# Handoverbeacon

![Handoverbeacon logo](logo/logo.png)

[![skills.sh](https://skills.sh/b/sathiya6060/handoverbeacon)](https://skills.sh/sathiya6060/handoverbeacon)
[![Masking tests](https://github.com/sathiya6060/handoverbeacon/actions/workflows/test.yml/badge.svg)](https://github.com/sathiya6060/handoverbeacon/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25720051.svg)](https://doi.org/10.5281/zenodo.25720051)

![demo](logo/demo.gif)

Agent skills for production support engineers and SRE teams, built for
Claude Code, Codex and Cursor. If your on-call work means incident
management, log analysis, RCA and root cause analysis on banking and
payment systems, these skills turn pre-redacted log excerpts and selected shift notes into a shift
handover, a manager update and an evidence-first payment failure RCA —
with PII masking applied before anything is quoted.

**One-line pitch:** plain AI chat guesses; these skills cite the log line
behind every claim, keep PAN/card/mobile/UPI/email/Aadhaar/IFSC/account values out of the output, report money
impact only from explicit amounts, and say "insufficient evidence"
instead of inventing a root cause.

## How it works

![How Handoverbeacon works](logo/how-it-works.png)

| Before (plain AI chat) | After (Handoverbeacon) |
|---|---|
| Guesses a root cause | First failure vs cascade, evidence line per claim |
| Quotes PAN/card/mobile as-is | PII masked before output, zero-leak tests in CI |
| Invents a money figure | ₹ impact only from explicit amounts, else `unknown` |
| Free-form handover, things buried | Fixed format every shift: open, watch, owners |

## Who this is for / not for

For: production support engineers and SREs on banking/payment systems
who write handovers, manager updates and RCAs under time pressure.
Not for: replacing your observability stack, or analysing logs you are
not allowed to share with an AI agent.

## Install

| Host | Command | Status |
|---|---|---|
| Any host via skills CLI | `npx skills add sathiya6060/handoverbeacon` | Tested 2026-12-02 — installs all 3 skills |
| Claude Code | `npx skills add sathiya6060/handoverbeacon -a claude-code` | Tested 2026-12-02 — 3 skills into `.claude/skills/` |
| Codex | `npx skills add sathiya6060/handoverbeacon -a codex` | Tested 2026-12-02 — 3 skills into `.agents/skills/` |
| Cursor | `npx skills add sathiya6060/handoverbeacon -a cursor` | Tested 2026-12-02 — 3 skills into `.agents/skills/` |

Installs verified 2026-12-02 by running each command in a clean temp
directory and checking the 3 skill folders landed at the paths above.
That verifies installation only, not in-host behaviour.

Then just talk to your agent: "write my shift handover from these notes",
"draft a manager update for this incident", "do an RCA on this log".

## Limits

- Pattern-based masking is a safety net, not a guarantee — names,
  addresses, unlabelled account numbers and ungrouped Aadhaar numbers
  are not caught. Review output before sharing
  (see [`SECURITY.md`](SECURITY.md)).
- No log collection, dashboards or alerting; it works on pre-redacted excerpts and
  selected notes you share in your agent session.
- Money impact and counts are only as good as the fields in your input;
  absent data is reported as `unknown`, never estimated.
- Planned work: see [ROADMAP.md](ROADMAP.md).

## The 3 skills

| Skill | Use it when | What you get |
|---|---|---|
| `shift-handover` | Every shift end — the daily must-use | Fixed-format handover: open incidents oldest first, watch list, pending actions with owner, silences expiring. Unknown fields say `not stated`, never invented. |
| `manager-update` | Every incident update to management | Plain-English impact, current status, what changed since last update, next update time. No invented ₹ figures or counts — `unknown` when not counted. |
| `log-rca` | Payment/banking log analysis after an incident | First failure vs cascade, timeline with evidence lines, failed transaction count, money impact only from explicit amounts, masking review before output. |

## Sample output

From the synthetic log in [`examples/payment-incident-1.log`](examples/payment-incident-1.log)
(full expected outputs in [`examples/expected-outputs.md`](examples/expected-outputs.md)):

```markdown
# RCA — payment-service payment failures
- **First failure:** 02:11:03 — database connection pool exhausted — evidence: `2026-01-15 02:11:03 ERROR db-pool connection wait timeout after 30000ms pool exhausted`
- **Cascade:** payment transactions failing with DB_TIMEOUT after the pool exhausted
- **Failed transactions:** 5 distinct transaction ids (retry not double-counted)
- **Money impact:** ₹4,798 (from explicit amount fields on the 5 failed transactions)
- **Likely cause:** database connection pool exhaustion (confidence: high)
Masking: PII patterns masked in all quoted lines.
```

And when the logs don't prove a cause, you get honesty instead of a guess:

```markdown
- **Money impact:** unknown (no amount fields in the provided logs)
- **Likely cause:** Root cause: insufficient evidence in the provided logs.
```

## Trust, by design

Production logs contain customer data. This pack is built so a support
lead can defend using it:

- **Masking tests, published.** [`tests/masking_test.py`](tests/masking_test.py)
  plants fake PAN, card, mobile, UPI, email, Aadhaar, IFSC and account
  values in the example logs and asserts zero leaks after masking. CI
  runs it on every push and pull request.
- **Credentials stop the skill.** A token, password, secret, api key or
  Bearer value is never masked, quoted or analysed: the skill stops and
  tells you to rotate it. Fixtures in `examples/should-stop/` prove it.
- **Honest evals.** `evals/run_evals.py` string-checks the published
  expected outputs; it does not call a model, so it does not prove live
  behaviour. See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the manual
  live check.
- **Evidence rule.** Every RCA claim cites the masked log line that proves
  it. No line, no claim.
- **Honest numbers.** Money impact comes only from explicit amount fields,
  deduplicated by transaction id. Absent amounts = `unknown`, never an
  estimate.
- **No network.** The skills are auditable markdown — no scripts phoning
  home, no log upload, nothing leaves your agent session. See
  [`SECURITY.md`](SECURITY.md), and
  [`docs/company-approval-summary.md`](docs/company-approval-summary.md)
  if you need a one-pager for compliance.
- **Fixed formats.** Handover and manager update look the same every
  time, so nothing gets buried at 2 AM.

## Author

Built by Sathiyaseelan S — 5 years of Java production support in the
banking domain. These are the workflows from real banking and payment
production support, written down as agent skills.

## Contributing

New payment-failure patterns and masking edge cases are welcome — see
[CONTRIBUTING.md](CONTRIBUTING.md) and the issue templates. Every pattern
needs a synthetic example; never put real customer data or real logs
into an issue.

⭐ If this saves you time on shift, a star helps other support engineers
find it.

## License

MIT — see [LICENSE](LICENSE).
