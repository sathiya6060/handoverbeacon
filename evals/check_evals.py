#!/usr/bin/env python3
"""Validate evals/evals.json structure. Stdlib only, no network."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
def main():
    try:
        data = json.loads((ROOT/"evals/evals.json").read_text(encoding="utf-8"))
    except Exception as e:
        print(f"FAIL: evals.json invalid: {e}"); return 1
    cases = data.get("cases", [])
    errors = []
    if not cases: errors.append("no cases")
    seen = set()
    for c in cases:
        for field in ("id","skill","input","expected_behaviours","forbidden_behaviours","must_contain"):
            if not c.get(field): errors.append(f"{c.get('id','?')}: missing/empty {field}")
        if not isinstance(c.get("must_not_contain"), list): errors.append(f"{c.get('id','?')}: must_not_contain must be a list")
        if c.get("id") in seen: errors.append(f"duplicate id {c.get('id')}")
        seen.add(c.get("id"))
        if c.get("input") and not (ROOT/c["input"]).exists():
            errors.append(f"{c.get('id')}: input file not found {c['input']}")
    for e in errors: print("FAIL:", e)
    print(f"{len(cases)} eval cases, {len(errors)} errors")
    return 1 if errors else 0
if __name__ == "__main__":
    sys.exit(main())
