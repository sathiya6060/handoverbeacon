# Company approval summary — Handoverbeacon

One page for a support lead to forward to compliance/security when asking
to use this pack at work.

## What it is

Three open-source AI agent skills (MIT licensed) for production support
work: `shift-handover` (shift handover notes), `manager-update` (incident
updates for management) and `log-rca` (evidence-first root cause analysis
of payment/banking logs). They run inside an AI agent the engineer already
uses (Claude Code, Codex, Cursor). Author: Sathiyaseelan S, 5 years of Java
production support in the banking domain.

## Data handling

- The skills are **plain markdown instruction files**. They contain no
  executable code, make **no network calls**, and have no server, account
  or telemetry.
- They read only the text the engineer pastes into their own agent
  session. Nothing is uploaded or stored by this pack.
- The agent host's own data-handling terms still apply to the session;
  this pack does not change them. Use only hosts your organisation has
  approved for the data involved.

## PII protection

- Every skill instructs masking before output: Indian PAN, card numbers
  (13–19 digits), Indian mobile numbers and UPI ids are replaced with
  `[MASKED]` in anything quoted. Token, password, secret, api key and
  Bearer values are never masked: the skill stops and asks the engineer
  to rotate the value and re-share without it.
- Published proof: `tests/masking_test.py` plants fake PAN/card/mobile/
  UPI values in synthetic example logs and asserts zero leaks after
  masking, and checks that credential fixtures trigger the stop; CI runs
  it on every change.
- Honest limit: masking is pattern-based. Free-text names/addresses or
  secrets under unusual field names may not match. Engineers must review
  output before sharing, as with any hand-written report.

## Accuracy controls

- Every RCA claim must cite the masked log line that proves it.
- Money impact is summed only from explicit amount fields; otherwise the
  output says `unknown`. Counts and ETAs are never invented.
- When logs do not prove a cause, the output states "insufficient
  evidence" instead of guessing.
- Handover/manager-update fields that were not stated are marked
  `not stated`, never filled in by inference.

## Review and pinning

- Full review = reading three short markdown files plus `SECURITY.md`.
- Pin the reviewed version (e.g. `@v0.1.0`) and review diffs before
  upgrading.

## What approval is being asked for

Use of these instruction files inside already-approved AI agent hosts,
with the same data-handling rules that apply to those hosts today. No new
vendor, no new data flow, no cost.
