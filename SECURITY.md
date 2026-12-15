# Security

## What this pack is

Three agent skills (`shift-handover`, `manager-update`, `log-rca`) written
as plain, auditable markdown (`SKILL.md` files), plus synthetic examples
and a masking test script. There is no server, no account and no telemetry
in this repository.

## No-network promise

- The skills contain **no executable code** and make **no network calls**.
  They are instructions your AI agent reads inside your own session.
- Nothing in this pack uploads, transmits or stores your logs, notes or
  incident data anywhere. What your agent host (Claude Code, Codex,
  Cursor, …) does with your session is governed by that host's own
  privacy and data-handling terms — review them for your environment.
- The only script in the repo, `tests/masking_test.py`, is stdlib-only
  Python, reads only the synthetic files under `examples/`, and makes no
  network calls. You can read it in one sitting; that is the point.

## What the skills read, and never send

- **Read:** only the text you give your agent in the session (shift notes,
  incident facts, log excerpts).
- **Never send:** the skills instruct the agent to mask PII before quoting
  anything in output, and contain no instruction to send data to any
  external service, URL or tool.

## Masking scope

The skills instruct masking, and `tests/masking_test.py` verifies the
patterns, for:

- Indian PAN (`ABCDE1234F` pattern)
- Card numbers, 13–19 digits, with or without space/dash separators
- Indian mobile numbers, with or without `+91`
- UPI ids and email addresses (one pattern covers both)
- Aadhaar numbers grouped 4-4-4 (space or dash)
- IFSC codes
- Bank account numbers when labelled (`account=`, `acct=`, `a/c=`)

Credentials are handled differently: `token=`, `password=`, `secret=`,
`api_key=`, `authorization=` values, `Bearer` tokens and private-key
headers are never masked. The skill stops, does not analyse or repeat
the value, and tells you to rotate it (a masked credential was still
pasted into the tool). Patterns: `skills/log-rca/masking-rules.md`.

### Masking limits — read this

Masking is pattern-based and is a safety net, not a guarantee:

- Names, addresses, unlabelled account numbers, ungrouped Aadhaar
  numbers, and secrets under non-standard field names may not match a
  pattern.
- An AI agent following instructions can still make mistakes. Always
  review output before sharing it outside your team, exactly as you would
  review a hand-written RCA.
- Do not paste production logs into any tool your organisation has not
  approved. This pack does not change your company's data-handling rules;
  it only reduces what ends up quoted in the output.

## Version pinning

For team or company use, pin the version you reviewed instead of tracking
the latest commit:

```bash
npx skills add sathiya6060/handoverbeacon@v0.1.0
```

Review the diff before upgrading. The skills are markdown, so a review is
a read-through of three short files.

## Reporting a problem

If you find a masking pattern that leaks, open an issue with a **synthetic**
example only — never real customer data, real logs or real secrets.
