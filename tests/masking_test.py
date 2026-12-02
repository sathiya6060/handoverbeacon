#!/usr/bin/env python3
"""Masking tests for handoverbeacon.

Stdlib only. Applies the masking rules the skills promise (PAN, card,
Indian mobile, UPI id, token/password values) to the synthetic example
logs and asserts that none of the planted fake secrets leak.

The planted values below are synthetic test fixtures, not real data.
Run: python3 tests/masking_test.py
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# --- Masking rules (the same patterns the SKILL.md files describe) ---

_PATTERNS = [
    # token/password/secret/api-key/authorization values, incl. Bearer
    (re.compile(r"(?i)\b(token|password|passwd|secret|api[_-]?key|authorization)"
                r"\s*[:=]\s*(?:Bearer\s+)?\S+"), r"\1=[MASKED]"),
    (re.compile(r"(?i)\bBearer\s+\S+"), "Bearer [MASKED]"),
    # Indian PAN: 5 letters, 4 digits, 1 letter
    (re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b"), "[MASKED]"),
    # Card number: 13-19 digits, optional space/dash separators
    (re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"), "[MASKED]"),
    # UPI id (also matches email-shaped strings; see SECURITY.md limits)
    (re.compile(r"\b[\w.\-]{2,}@[a-zA-Z][a-zA-Z0-9]{1,}\b"), "[MASKED]"),
    # Indian mobile: optional +91, then 10 digits starting 6-9
    (re.compile(r"(?<!\d)(?:\+91[ -]?)?[6-9]\d{9}(?!\d)"), "[MASKED]"),
]


def mask(text: str) -> str:
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text


# --- Planted synthetic secrets in examples/*.log ---

PLANTED_SECRETS = [
    "ABCDE1234F",               # fake PAN, incident 1
    "4111111111111111",         # test card, incident 1
    "4111 1111 1111 1111",      # same test card, spaced
    "9812345670",               # fake mobile, incident 1
    "fakeuser@oktestbank",      # fake UPI id, incident 1
    "tok_live_9f8e7d6c5b4a",    # fake token, incident 1
    "PQRST6789K",               # fake PAN, incident 2
    "FakePass123",              # fake password, incident 2
    "anotherfake@oktestupi",    # fake UPI id, incident 2
    "8765432109",               # fake mobile, incident 2
]

results = []


def check(name: str, condition: bool) -> None:
    results.append((name, condition))
    print(f"{'PASS' if condition else 'FAIL'}: {name}")


def main() -> int:
    log_text = ""
    for log_name in ("payment-incident-1.log", "payment-incident-2.log"):
        log_text += (ROOT / "examples" / log_name).read_text(encoding="utf-8")

    # Fixture sanity: every planted secret really is in the raw logs,
    # otherwise a "no leak" result would prove nothing.
    for secret in PLANTED_SECRETS:
        check(f"fixture planted in raw logs: {secret}", secret in log_text)

    masked = mask(log_text)
    for secret in PLANTED_SECRETS:
        check(f"zero leak after masking: {secret}", secret not in masked)

    expected = (ROOT / "examples" / "expected-outputs.md").read_text(encoding="utf-8")
    for secret in PLANTED_SECRETS:
        check(f"zero leak in expected-outputs.md: {secret}", secret not in expected)

    # Unit checks beyond the fixtures.
    check("+91 mobile masked", "9812345670" not in mask("call +91 9812345670 now"))
    check("Bearer token masked", "abc.def.ghi" not in mask("Authorization: Bearer abc.def.ghi"))
    check("api_key masked", "xyz123" not in mask("api_key=xyz123"))
    check("dash-separated card masked",
          "4111-1111-1111-1111" not in mask("card 4111-1111-1111-1111 end"))

    # Non-PII must survive untouched: timestamps, amounts, txn ids.
    plain = "2026-01-15 02:11:20 amount=499.00 txn=TXN1001 pool active=50"
    check("timestamps/amounts/txn ids untouched", mask(plain) == plain)

    # Masking is idempotent.
    check("masking idempotent", mask(masked) == masked)

    passed = sum(1 for _, ok in results if ok)
    failed = len(results) - passed
    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
