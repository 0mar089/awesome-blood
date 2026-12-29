#!/usr/bin/env python3
"""Write the results in README.md from projects.tsv and checked.json. --check fails if they differ or a row is malformed."""
import csv
import datetime
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKS = {"pass": "✅", "update": "🔧", "older": "🕰️", "untested": "➖", "other": "➖"}
START, END = "<!-- projects:start -->\n", "<!-- projects:end -->"
CHECKED = "<!-- checked:start -->\n", "<!-- checked:end -->"


def rows():
    with (ROOT / "projects.tsv").open(encoding="utf-8", newline="") as f:
        out = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    seen = set()
    for r in out:
        if None in r or None in r.values() or not all(r.values()):
            sys.exit(f"projects.tsv: wrong number of columns: {r}")
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", r["repo"]) or r["repo"].lower() in seen:
            sys.exit(f"projects.tsv: bad or repeated repo: {r['repo']}")
        if r["status"] not in MARKS or not re.fullmatch(r"[0-9a-f]{12}" + "|-" * (r["status"] == "untested"), r["commit"]) or "|" in r["description"]:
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


def checked():
    info = json.loads((ROOT / "checked.json").read_text(encoding="utf-8"))
    day = datetime.date.fromisoformat(info["date"])
    if not re.fullmatch(r"\d+\.\d+\.\d+", info["blood"]):
        sys.exit("checked.json: bad Blood version")
    return f"**Results from {day.day} {day:%B %Y}, with Blood {info['blood']} on Linux.**\n"


def put(text, marks, body):
    head, rest = text.split(marks[0])
    return head + marks[0] + body + marks[1] + rest.split(marks[1])[1]


def main():
    path = ROOT / "README.md"
    old = path.read_text(encoding="utf-8")
    new = put(put(old, CHECKED, checked()), (START, END), "\n" + tables(rows()))
    if "--check" in sys.argv[1:]:
        if new != old:
            sys.exit("README.md is out of date: run python3 scripts/build_readme.py")
        return
    path.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
