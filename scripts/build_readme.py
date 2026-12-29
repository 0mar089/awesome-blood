#!/usr/bin/env python3
"""Write the project tables in README.md from projects.tsv. --check fails if they differ or a row is malformed."""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKS = {"pass": "✅", "update": "🔧", "older": "🕰️", "untested": "➖", "other": "➖"}
START, END = "<!-- projects:start -->\n", "<!-- projects:end -->"


def rows():
    with (ROOT / "projects.tsv").open(encoding="utf-8", newline="") as f:
        out = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    seen = set()
    for r in out:
        if None in r or None in r.values() or not all(r.values()):
            sys.exit(f"projects.tsv: wrong number of columns: {r}")
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", r["repo"]) or r["repo"].lower() in seen:
            sys.exit(f"projects.tsv: bad or repeated repo: {r['repo']}")
        if r["status"] not in MARKS or not re.fullmatch(r"[0-9a-f]{12}", r["commit"]) or "|" in r["description"]:
            sys.exit(f"projects.tsv: bad status, commit or description: {r['repo']}")
        seen.add(r["repo"].lower())
    return out


def tables(items):
    text = ""
    for section in dict.fromkeys(r["section"] for r in items):
        text += f"## {section}\n\n| | Project | What it does |\n| :-: | --- | --- |\n"
        for r in items:
            if r["section"] == section:
                name = r["repo"].split("/")[1]
                text += f"| {MARKS[r['status']]} | [{name}](https://github.com/{r['repo']}) | {r['description']} |\n"
        text += "\n"
    return text


def main():
    path = ROOT / "README.md"
    old = path.read_text(encoding="utf-8")
    head, rest = old.split(START)
    new = head + START + "\n" + tables(rows()) + END + rest.split(END)[1]
    if "--check" in sys.argv[1:]:
        if new != old:
            sys.exit("README.md is out of date: run python3 scripts/build_readme.py")
        return
    path.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
