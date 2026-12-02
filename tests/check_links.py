#!/usr/bin/env python3
"""Check relative markdown links/images point to existing files.
Stdlib only, no network. logo/demo.gif is exempt: README placeholder
for a demo GIF not yet recorded."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
EXEMPT = {"logo/demo.gif"}
LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
def main():
    errors = []
    for md in sorted(ROOT.rglob("*.md")):
        if ".github" in md.parts: continue
        for target in LINK.findall(md.read_text(encoding="utf-8")):
            t = target.strip().split("#")[0].split(" ")[0]
            if not t or t.startswith(("http://","https://","mailto:")): continue
            rel = (md.parent / t).resolve()
            try: rel_s = str(rel.relative_to(ROOT.resolve()))
            except ValueError: rel_s = t
            if rel_s in EXEMPT: continue
            if not rel.exists(): errors.append(f"{md.relative_to(ROOT)}: broken link {target}")
    for e in errors: print("FAIL:", e)
    print(f"link check: {len(errors)} broken")
    return 1 if errors else 0
if __name__ == "__main__":
    sys.exit(main())
