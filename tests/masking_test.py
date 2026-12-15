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
    data = json.loads(block.group(1))
    mask_p = [(re.compile(r["pattern"]), r["replacement"]) for r in data["mask"]]
    stop_p = [re.compile(r["pattern"]) for r in data["stop"]]
    return mask_p, stop_p

_PATTERNS, _STOP = load_patterns()

def stop_hits(text):
    return any(p.search(text) for p in _STOP)

def mask(text):
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text

PLANTED_PII = [
    "ABCDE1234F", "4111111111111111", "4111 1111 1111 1111", "9812345670",
    "fakeuser@oktestbank",
    "PQRST6789K", "anotherfake@oktestupi", "8765432109",
    "testpayer@okfakeupi", "7654321098", "LMNOP3456Q",
    "6543210987", "fakepayer@oktestpay",
    "2345 6789 0123", "TEST0123456", "123456789012",
    "fake.customer@example.com", "987654321012", "9123456780",
]
PLANTED_CREDENTIALS = [
    "tok_live_9f8e7d6c5b4a", "FakePass123", "tok_test_1a2b3c4d",
    "FAKEKEY00112233", "FakeSecret998877",
]
PLANTED_SECRETS = PLANTED_PII + PLANTED_CREDENTIALS

results = []
def check(name, condition):
    results.append((name, condition))
    print(f"{'PASS' if condition else 'FAIL'}: {name}")

def read_all(paths):
    return "".join(p.read_text(encoding="utf-8") for p in sorted(paths))

def main():
    ex = ROOT / "examples"
    analysable = list(ex.glob("*.log")) + list(ex.glob("*.txt"))
    stopfix = list((ex / "should-stop").glob("*"))
    log_text = read_all(analysable)
    for secret in PLANTED_PII:
        check(f"PII fixture planted in analysable examples: {secret}", secret in log_text)
    masked = mask(log_text)
    for secret in PLANTED_PII:
        check(f"zero PII leak after masking: {secret}", secret not in masked)
    for p in analysable:
        check(f"no credential in analysable example: {p.name}", not stop_hits(p.read_text(encoding="utf-8")))
    check("should-stop fixtures exist", len(stopfix) >= 3)
    for p in stopfix:
        check(f"should-stop fixture triggers stop: {p.name}", stop_hits(p.read_text(encoding="utf-8")))
    stop_text = read_all(stopfix)
    for secret in PLANTED_CREDENTIALS:
        check(f"credential fixture planted in should-stop: {secret}", secret in stop_text)
    expected = (ROOT / "examples/expected-outputs.md").read_text(encoding="utf-8")
    for secret in PLANTED_SECRETS:
        check(f"zero leak in expected-outputs.md: {secret}", secret not in expected)
    canon = (ROOT / "skills/log-rca/masking-rules.md").read_bytes()
    for s in ("shift-handover", "manager-update"):
        check(f"{s} has identical standalone masking-rules.md",
              (ROOT / f"skills/{s}/masking-rules.md").read_bytes() == canon)
        sk = (ROOT / f"skills/{s}/SKILL.md").read_text(encoding="utf-8")
        check(f"{s} SKILL.md references only its own masking-rules.md", "skills/log-rca" not in sk and "(masking-rules.md)" in sk)
    for ok in ["token=[MASKED]", "Authorization: Bearer [REDACTED]", "password: ***",
               "the signing secret was rotated yesterday", "Bearer token expired",
               "password=<redacted>", "token=\nnext line", "basic information shared"]:
        check(f"no false stop: {ok}", not stop_hits(ok))
    for bad in ["api_key=xyz123", "Authorization: Bearer abc.def.ghi1234", "password=Hunter2x",
                "-----BEGIN RSA PRIVATE KEY-----", "secret: abcd",
                "access_token=abc123xyz", "client_secret: s3cr3tvalue", '{"password": "Hunter2x"}',
                "x-api-key: abcd1234", "pwd=Pass1234", "Authorization: Basic dXNlcjpwYXNz",
                "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0In0.abcdEFGH", "AKIAIOSFODNN7EXAMPLE",
                "ghp_abcdefghijklmnopqrstuvwxyz0123", "db url postgres://admin:Pw12345@dbhost/x",
                "tok_live_9f8e7d6c5b4a"]:
        check(f"stop detected: {bad}", stop_hits(bad))
    check("+91 mobile masked", "9812345670" not in mask("call +91 9812345670 now"))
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
