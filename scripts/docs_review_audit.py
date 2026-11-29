"""Перелік документів із простроченою review_date у front matter.

Запуск: python scripts/docs_review_audit.py [--fail] [--today YYYY-MM-DD]
За замовчуванням лише інформує (код 0). З --fail повертає 1, якщо є прострочені.
"""
import argparse
import pathlib
import re
import sys
from datetime import date

FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
FIELD = re.compile(r"^(owner|review_date|status):\s*(.+?)\s*$", re.M)


def read_passport(path):
    match = FRONT.match(path.read_text(encoding="utf-8"))
    if not match:
        return {}
    return dict(FIELD.findall(match.group(1)))


def find_overdue(root, today):
    overdue, missing = [], []
    for path in sorted(root.rglob("*.md")):
        passport = read_passport(path)
        raw = passport.get("review_date")
        if not raw:
            missing.append(path)
            continue
        if date.fromisoformat(raw) < today:
            overdue.append((path, raw, passport.get("owner", "?")))
    return overdue, missing


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="docs")
    parser.add_argument("--today", default=date.today().isoformat())
    parser.add_argument("--fail", action="store_true")
    args = parser.parse_args()
    overdue, missing = find_overdue(pathlib.Path(args.root), date.fromisoformat(args.today))
    for path, raw, owner in overdue:
        print(f"OVERDUE  {path}  review_date={raw}  owner={owner}")
    for path in missing:
        print(f"NO-PASSPORT  {path}")
    print(f"Прострочених: {len(overdue)}, без паспорта: {len(missing)}")
    return 1 if args.fail and (overdue or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
