#!/usr/bin/env python3
"""Deterministic eval runner. Stdlib only, no network, no model calls.

For each case in evals/evals.json, find the matching section in
examples/expected-outputs.md (heading contains the input file name) and
assert every must_contain string is present and every must_not_contain
string is absent in that section. Also assert no planted fake secret
from tests/masking_test.py appears anywhere in expected-outputs.md.

This checks the published expected outputs stay honest; it does not run
a model, so it cannot prove an agent will behave this way live.
Run: python3 evals/run_evals.py
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def planted_secrets():
    spec = importlib.util.spec_from_file_location(
        "masking_test", ROOT / "tests/masking_test.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.PLANTED_SECRETS


def sections(text):
    parts = re.split(r"(?m)^## (?=\d+\.)", text)
    return parts[1:]  # drop preamble


def main():
    data = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))
    expected = (ROOT / "examples/expected-outputs.md").read_text(encoding="utf-8")
    secs = sections(expected)
    errors = []
    checks = 0
    for case in data.get("cases", []):
        base = Path(case["input"]).name
        match = [s for s in secs if base in s.split("\n", 1)[0]]
        if len(match) != 1:
            errors.append(f"{case['id']}: {len(match)} expected-output sections for {base}")
            continue
        sec = match[0]
        for marker in case.get("must_contain", []):
            checks += 1
            if marker not in sec:
                errors.append(f"{case['id']}: missing must_contain {marker!r}")
        for marker in case.get("must_not_contain", []):
            checks += 1
            if marker in sec:
                errors.append(f"{case['id']}: forbidden must_not_contain {marker!r} present")
    for secret in planted_secrets():
        checks += 1
        if secret in expected:
            errors.append(f"planted secret leaked in expected-outputs.md: {secret}")
    for e in errors:
        print("FAIL:", e)
    print(f"{len(data.get('cases', []))} eval cases, {checks} checks, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
