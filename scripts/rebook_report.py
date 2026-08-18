#!/usr/bin/env python3
"""
Decide which past clients are due for a rebook, and in what order to work them.

Corporate headshot revenue is recurring, and almost nobody works the list. The
photographer shot a company a year ago; since then people joined, people left,
and everyone's photo aged. The repeat booking is sitting right there and it goes
unclaimed because there is no system telling the photographer *who* to call
*when*, and *why*.

That is all this does. It reads a plain clients.csv, works out how long it has
been since each client's last shoot, and sorts them into:

  - not yet         too early to reach out, leave alone
  - due soon        inside the pre-anniversary window, the ideal time to plan it
  - due (overdue)    past the cadence, photos are visibly stale, relationship warm
  - long overdue     cold, worth a softer re-approach, lower yield

Then it suppresses anyone contacted too recently or snoozed to a future date, so
the photographer never nags their best clients, and ranks the rest so the scarce
hour of outreach goes to the highest-value warm clients first.

It never writes a message. Drafting is the skill's job; this is the arithmetic.

Standard library only. No pip install.

Usage:
    python3 rebook_report.py --clients clients.csv
    python3 rebook_report.py --clients clients.csv --today 2026-08-18 --shortlist 5
    python3 rebook_report.py --clients clients.csv --default-cadence 12 \
        --lead-months 2 --min-gap-days 21 --cold-multiple 1.5
"""

import argparse
import csv
import sys
from datetime import date, datetime
from pathlib import Path

# Pipeline states. A client with no status (or "Active") is in the tracked pool
# and eligible for outreach when due. The in-flight states are suppressed from
# fresh outreach but surfaced in the pipeline view so nothing is dropped.
IN_FLIGHT = {"contacted", "interested", "quoted", "booked"}
COLD = {"declined", "dormant"}


def parse_date(s, field, company, flags):
    s = (s or "").strip()
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    flags.append(f"{company}: could not read {field} '{s}' (want YYYY-MM-DD)")
    return None


def months_between(then, now):
    """Whole months elapsed from `then` to `now`, day-aware."""
    m = (now.year - then.year) * 12 + (now.month - then.month)
    if now.day < then.day:
        m -= 1
    return m


def load(path):
    p = Path(path)
    if not p.exists():
        sys.exit(f"Clients file not found: {p}")
    with p.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not any(
                (h or "").strip().lower() == "company" for h in reader.fieldnames):
            sys.exit("clients.csv needs a 'company' column — one row per client company.")
        rows = []
        for raw in reader:
            row = {(k or "").strip().lower(): (v or "").strip()
                   for k, v in raw.items() if k is not None}
            if row.get("company"):
                rows.append(row)
            elif any(row.values()):
                # a row with data but no company name is a data problem, not a client
                row["__nameless__"] = True
                rows.append(row)
    if not rows:
        sys.exit(f"No clients in {p}.")
    return rows


def value_proxy(c):
    """A rough size for ranking: real invoice value if given, else headcount."""
    for key in ("value", "headcount"):
        v = c.get(key, "").replace("$", "").replace(",", "").strip()
        if v:
            try:
                return float(v)
            except ValueError:
                pass
    return 0.0


def classify(c, today, default_cadence, lead, min_gap, cold_multiple, flags):
    """Return (bucket, months_since, cadence) for one client."""
    company = c.get("company", "?")
    last = parse_date(c.get("last_shoot_date", ""), "last_shoot_date", company, flags)
    status = c.get("status", "").strip().lower()

    if status in COLD:
        return ("cold-listed", None, None)

    # Per-client cadence override, else the business default.
    cadence = default_cadence
    ov = c.get("cadence_months", "").strip()
    if ov:
        try:
            cadence = int(float(ov))
        except ValueError:
            flags.append(f"{company}: cadence_months '{ov}' is not a number, using default")

    # Snooze: a future next_action_date parks the client until then.
    nxt = parse_date(c.get("next_action_date", ""), "next_action_date", company, flags)
    if nxt and nxt > today:
        return ("snoozed", None, cadence)

    # Suppress anyone contacted within the minimum gap — an attempt is in flight.
    last_contacted = parse_date(c.get("last_contacted", ""), "last_contacted",
                                company, flags)
    if last_contacted and (today - last_contacted).days < min_gap:
        return ("recently-contacted", None, cadence)

    if status in IN_FLIGHT:
        return ("in-flight", None, cadence)

    if last is None:
        flags.append(f"{company}: no usable last_shoot_date, cannot time a rebook")
        return ("unknown-date", None, cadence)

    months = months_between(last, today)
    if months < cadence - lead:
        return ("not-yet", months, cadence)
    if months < cadence:
        return ("due-soon", months, cadence)
    if months < cadence * cold_multiple:
        return ("due", months, cadence)
    return ("long-overdue", months, cadence)


# Outreach order. Warm-overdue first (clear reason, warm relationship), then the
# plan-ahead window, then the cold tail.
BUCKET_ORDER = ["due", "due-soon", "long-overdue", "snoozed", "not-yet",
                "in-flight", "recently-contacted", "unknown-date", "cold-listed"]
WARM = {"due", "due-soon"}


def main():
    ap = argparse.ArgumentParser(
        description="Decide which past clients are due for a rebook, and in what order.")
    ap.add_argument("--clients", required=True)
    ap.add_argument("--today", help="Override today's date for testing, YYYY-MM-DD")
    ap.add_argument("--default-cadence", type=int, default=12,
                    help="Months between shoots when a client has no override (default 12)")
    ap.add_argument("--lead-months", type=int, default=2,
                    help="How early to open the outreach window before the anniversary, "
                         "so it lands in the client's planning and budget (default 2)")
    ap.add_argument("--min-gap-days", type=int, default=21,
                    help="Suppress a client contacted within this many days (default 21)")
    ap.add_argument("--cold-multiple", type=float, default=1.5,
                    help="Past this multiple of the cadence, the relationship is treated "
                         "as cold and gets a softer re-approach (default 1.5)")
    ap.add_argument("--shortlist", type=int, default=5,
                    help="How many warm clients to name in the 'call these first' list")
    args = ap.parse_args()

    today = (datetime.strptime(args.today, "%Y-%m-%d").date()
             if args.today else date.today())

    clients = load(args.clients)
    flags = []
    buckets = {b: [] for b in BUCKET_ORDER}

    for c in clients:
        if c.get("__nameless__"):
            flags.append("A row has data but no company name — never invent one; fix the row.")
            continue
        bucket, months, cadence = classify(
            c, today, args.default_cadence, args.lead_months,
            args.min_gap_days, args.cold_multiple, flags)
        buckets[bucket].append((c, months, cadence))

    total = sum(1 for c in clients if not c.get("__nameless__"))
    print(f"{total} clients tracked   ·   as of {today}\n")

    labels = {
        "due": "DUE — past the cadence, photos are a year+ old",
        "due-soon": "DUE SOON — inside the plan-ahead window",
        "long-overdue": "LONG OVERDUE — relationship cold, softer re-approach",
        "snoozed": "SNOOZED — parked until their next_action_date",
        "not-yet": "NOT YET — too early, leave alone",
        "in-flight": "IN FLIGHT — an outreach attempt is already open",
        "recently-contacted": "RECENTLY CONTACTED — suppressed so you don't nag",
        "unknown-date": "NO SHOOT DATE — can't be timed until fixed",
        "cold-listed": "DECLINED / DORMANT — not in active rotation",
    }

    def line(c, months, cadence):
        vp = value_proxy(c)
        size = ""
        if c.get("headcount"):
            size = f", {c['headcount']} people"
        age = f"{months}mo since last shoot" if months is not None else ""
        detail = " · ".join(x for x in [age, f"cadence {cadence}mo" if cadence else ""] if x)
        contact = c.get("contact_name") or "[CONFIRM: contact]"
        return f"  - {c['company']}{size} — {contact}" + (f"  ({detail})" if detail else "")

    for b in BUCKET_ORDER:
        group = buckets[b]
        if not group:
            continue
        # rank within a bucket by size, biggest first
        group.sort(key=lambda t: -value_proxy(t[0]))
        print(f"{labels[b]}  ({len(group)})")
        for c, months, cadence in group:
            print(line(c, months, cadence))
        print()

    # The shortlist: the warm due clients that are worth this week's outreach hour,
    # ranked by size across both warm buckets.
    warm = [(c, m, cad) for b in ("due", "due-soon") for (c, m, cad) in buckets[b]]
    warm.sort(key=lambda t: -value_proxy(t[0]))
    if warm:
        n = min(args.shortlist, len(warm))
        print(f"CALL THESE FIRST (top {n} warm clients by size):")
        for c, months, cadence in warm[:n]:
            why = "photos are stale" if months is not None and cadence and months >= cadence \
                  else "plan ahead before the anniversary"
            print(f"  {c['company']} — {c.get('contact_name') or '[CONFIRM: contact]'}"
                  f"  ({why})")
        print()

    if flags:
        print(f"FLAGS ({len(flags)}):")
        for f in flags:
            print(f"  ! {f}")
        print()

    # A quiet week is a real answer, not a failure.
    if not warm and not any(buckets[b] for b in ("long-overdue", "snoozed")):
        print("Nobody is due right now. That is a real answer — don't manufacture "
              "outreach to clients who aren't ready.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
