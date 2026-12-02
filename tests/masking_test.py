#!/usr/bin/env python3
"""Masking tests for handoverbeacon. Stdlib only.

Patterns are parsed from skills/log-rca/masking-rules.md (the single
source the skills reference), applied to the synthetic example logs, and
asserted to leak none of the planted fake secrets. Planted values are
synthetic fixtures, not real data.
Run: python3 tests/masking_test.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load_patterns():
    text = (ROOT / "skills/log-rca/masking-rules.md").read_text(encoding="utf-8")
    block = re.search(r"```json\n(.*?)\n```", text, re.S)
    if not block:
        raise SystemExit("FAIL: no JSON pattern block in masking-rules.md")
    return [(re.compile(r["pattern"]), r["replacement"]) for r in json.loads(block.group(1))]

_PATTERNS = load_patterns()

def mask(text):
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text

PLANTED_SECRETS = [
    "ABCDE1234F", "4111111111111111", "4111 1111 1111 1111", "9812345670",
    "fakeuser@oktestbank", "tok_live_9f8e7d6c5b4a",
    "PQRST6789K", "FakePass123", "anotherfake@oktestupi", "8765432109",
    "testpayer@okfakeupi", "7654321098", "LMNOP3456Q",
    "tok_test_1a2b3c4d", "6543210987", "fakepayer@oktestpay",
    "2345 6789 0123", "TEST0123456", "123456789012",
    "fake.customer@example.com",
]

results = []
def check(name, condition):
    results.append((name, condition))
    print(f"{'PASS' if condition else 'FAIL'}: {name}")

def main():
    log_text = ""
    for path in sorted((ROOT / "examples").glob("*.log")):
        log_text += path.read_text(encoding="utf-8")
    for secret in PLANTED_SECRETS:
        check(f"fixture planted in raw logs: {secret}", secret in log_text)
    masked = mask(log_text)
    for secret in PLANTED_SECRETS:
        check(f"zero leak after masking: {secret}", secret not in masked)
    expected = (ROOT / "examples/expected-outputs.md").read_text(encoding="utf-8")
    for secret in PLANTED_SECRETS:
        check(f"zero leak in expected-outputs.md: {secret}", secret not in expected)
    check("+91 mobile masked", "9812345670" not in mask("call +91 9812345670 now"))
    check("Bearer token masked", "abc.def.ghi" not in mask("Authorization: Bearer abc.def.ghi"))
    check("api_key masked", "xyz123" not in mask("api_key=xyz123"))
    check("grouped card fully masked (no aadhaar overlap leak)", mask("card 4111 1111 1111 1111 end") == "card [MASKED] end")
    check("dash-separated card masked", "4111-1111-1111-1111" not in mask("card 4111-1111-1111-1111 end"))
    check("aadhaar grouped masked", "2345" not in mask("aadhaar 2345-6789-0123 end"))
    check("ifsc masked", "TEST0123456" not in mask("ifsc=TEST0123456 end"))
    check("labelled account masked", "123456789012" not in mask("acct: 123456789012 end"))
    check("a/c masked", "123456789012" not in mask("a/c=123456789012 end"))
    check("email masked", "fake.customer@example.com" not in mask("mail fake.customer@example.com end"))
    plain = "2026-01-15 02:11:20 amount=499.00 txn=TXN1001 pool active=50"
    check("timestamps/amounts/txn ids untouched", mask(plain) == plain)
    plain2 = "2026-03-10 09:15:40 amount=1250.00 txn=UPI3002 rtt=8200ms status=502"
    check("date/time/amount/txn untouched (aadhaar/ifsc fp)", mask(plain2) == plain2)
    check("masking idempotent", mask(masked) == masked)
    passed = sum(1 for _, ok in results if ok)
    print(f"\n{passed} passed, {len(results)-passed} failed")
    return 1 if passed != len(results) else 0

if __name__ == "__main__":
    sys.exit(main())
