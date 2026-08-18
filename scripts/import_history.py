#!/usr/bin/env python3
"""
Bootstrap clients.csv from the shoot folders Shoot Day Commander and Gallery
Delivery Kit already produced.

A photographer who has run those skills already has the raw material for a rebook
list sitting on disk: one folder per shoot, named client-slug-YYYY-MM-DD, each
with a roster. This reads that history and turns it into one row per client
company, keeping the most recent shoot date, so the rebook clock starts from real
work instead of a blank spreadsheet.

It is deliberately non-destructive. If clients.csv already exists, it updates the
shoot date and headcount for companies it recognises and appends new ones, but
never touches the columns the photographer maintains by hand — contact, status,
cadence, value, notes, snooze dates. Those are the relationship, and this script
does not own them.

Standard library only. No pip install.

Usage:
    python3 import_history.py --shoots ./shoots --out clients.csv
    python3 import_history.py --shoots ./shoots --out clients.csv --dry-run
"""

import argparse
import csv
import re
import sys
from pathlib import Path

# Columns this script is allowed to set. Everything else in an existing
# clients.csv is the photographer's and is preserved untouched.
OWNED = {"company", "last_shoot_date", "headcount", "shoot_type"}
ALL_COLUMNS = ["company", "contact_name", "contact_email", "last_shoot_date",
               "shoot_type", "headcount", "cadence_months", "value", "status",
               "last_contacted", "next_action_date", "notes"]

FOLDER_RE = re.compile(r"^(?P<slug>.+)-(?P<date>\d{4}-\d{2}-\d{2})$")
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp", ".heic", ".dng"}


def deslug(slug):
    return " ".join(w.capitalize() for w in re.split(r"[-_]+", slug) if w)


def client_from_markdown(folder):
    """Prefer a real client name from shoot-day.md / delivery.md over the slug."""
    for name in ("shoot-day.md", "delivery.md"):
        p = folder / name
        if not p.exists():
            continue
        for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = re.search(r"\*\*Client:\*\*\s*(.+?)\s*$", ln)
            if m:
                val = m.group(1).strip()
                if val and not val.startswith("[CONFIRM"):
                    return val
    return None


def headcount_from_roster(folder):
    """People photographed, if a roster is there. Prefer real attendance."""
    p = folder / "roster.csv"
    if not p.exists():
        return None
    with p.open(newline="", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f)
                if any((v or "").strip() for v in r.values())]
    if not rows:
        return None
    lc = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()}
          for r in rows]
    shot = [r for r in lc if r.get("attendance", "").lower() in
            {"photographed", "recaptured"}]
    return len(shot) if shot else len(lc)


def scan(shoots_dir):
    d = Path(shoots_dir)
    if not d.is_dir():
        sys.exit(f"Shoots folder not found: {d}")
    found = {}
    skipped = []
    for sub in sorted(p for p in d.iterdir() if p.is_dir()):
        m = FOLDER_RE.match(sub.name)
        if not m:
            skipped.append(sub.name)
            continue
        # Key on the folder slug, not the resolved company name. The slug is the
        # stable identity across a company's shoots; the name pulled from a
        # delivery.md can vary ("Meridian Law" vs "Meridian Law LLP") or be
        # absent, and keying on it splits one company into several rows.
        key = m.group("slug").strip().lower()
        shoot_date = m.group("date")
        company = client_from_markdown(sub) or deslug(m.group("slug"))
        head = headcount_from_roster(sub)
        if key not in found or shoot_date > found[key]["last_shoot_date"]:
            found[key] = {"company": company, "last_shoot_date": shoot_date,
                          "headcount": str(head) if head else "",
                          "shoot_type": ""}
    return found, skipped


def load_existing(path):
    p = Path(path)
    if not p.exists():
        return {}, list(ALL_COLUMNS)
    with p.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = [(h or "").strip() for h in (reader.fieldnames or [])]
        rows = {}
        for raw in reader:
            r = {(k or "").strip().lower(): (v or "").strip()
                 for k, v in raw.items() if k is not None}
            if r.get("company"):
                rows[r["company"].strip().lower()] = r
    # ensure our columns exist in the output header
    lower = {c.lower() for c in cols}
    for c in ALL_COLUMNS:
        if c not in lower:
            cols.append(c)
    return rows, cols


def main():
    ap = argparse.ArgumentParser(
        description="Build clients.csv from Shoot Day Commander / Gallery Delivery Kit folders.")
    ap.add_argument("--shoots", required=True, help="Folder holding the per-shoot folders")
    ap.add_argument("--out", default="clients.csv")
    ap.add_argument("--dry-run", action="store_true",
                    help="Show what would change and write nothing")
    args = ap.parse_args()

    found, skipped = scan(args.shoots)
    if not found:
        print("No client-slug-YYYY-MM-DD folders found. Nothing to import.")
        if skipped:
            print("Skipped (name not in client-slug-YYYY-MM-DD form): "
                  + ", ".join(skipped))
        return 0

    existing, cols = load_existing(args.out)
    added, updated = [], []

    for info in found.values():
        key = info["company"].strip().lower()
        if key in existing:
            row = existing[key]
            old_date = row.get("last_shoot_date", "")
            if info["last_shoot_date"] > old_date:
                row["last_shoot_date"] = info["last_shoot_date"]
                if info["headcount"]:
                    row["headcount"] = info["headcount"]
                updated.append(f"{info['company']}: {old_date or '—'} -> "
                               f"{info['last_shoot_date']}")
        else:
            row = {c.lower(): "" for c in cols}
            row.update(info)
            row.setdefault("status", "Active")
            existing[key] = row
            added.append(f"{info['company']} ({info['last_shoot_date']}, "
                         f"{info['headcount'] or '?'} people)")

    print(f"Scanned {args.shoots}: {len(found)} client(s) across the shoot folders.\n")
    if added:
        print(f"NEW ({len(added)}):")
        for a in added:
            print(f"  + {a}")
        print()
    if updated:
        print(f"UPDATED last_shoot_date ({len(updated)}):")
        for u in updated:
            print(f"  ~ {u}")
        print()
    if not added and not updated:
        print("Everything already current. No changes.\n")
    if skipped:
        print(f"Skipped {len(skipped)} folder(s) not named client-slug-YYYY-MM-DD: "
              + ", ".join(skipped) + "\n")

    if args.dry_run:
        print("--dry-run: nothing written.")
        return 0

    lookup = {c.lower(): c for c in cols}
    with Path(args.out).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for key in sorted(existing, key=lambda k: existing[k].get("last_shoot_date", ""),
                          reverse=True):
            r = existing[key]
            w.writerow({lookup[k]: v for k, v in r.items() if k in lookup})
    print(f"Wrote {args.out} — {len(existing)} clients. Manual columns preserved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
