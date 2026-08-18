---
name: rebook-engine
description: >
  Reusable client template for a headshot or corporate photography business. Turns a book of
  past clients into repeat bookings: works out which clients are due for an annual refresh or a
  new-hire top-up, reaching out before the anniversary so it lands in their budget, suppresses
  anyone contacted too recently or snoozed so you never nag your best clients, ranks the due
  list so your scarce outreach hour goes to the highest-value warm clients first, and drafts the
  re-engagement email. Bootstraps its client list from the shoot folders Shoot Day Commander and
  Gallery Delivery Kit already produced, or from a plain CSV you type in. State lives in one
  clients.csv, no database or connectors. Approval gate before any client-facing message goes
  out; draft-only. Trigger on "who should I rebook", "who's due for a refresh", "which clients
  haven't I shot in a while", "which past clients are overdue", "annual refresh outreach",
  "new-hire top-up", "work my client list", "chase repeat business", "who can I follow up with",
  "build my client list", "import my shoot history", "rebook my clients", or "who hasn't booked
  in a year". Always use this skill for the full rebook workflow — the timing and suppression
  are a decision that has to run in code, not by gut, or you end up nagging the wrong clients.
compatibility: >
  No connectors required. Python 3 (standard library only, no pip install) for the two bundled
  scripts. State lives in one plain clients.csv the photographer owns. Reads the per-shoot
  folders written by shoot-day-commander and gallery-delivery-kit to bootstrap the client list,
  and works standalone from any CSV with company and last_shoot_date columns. Gmail MCP is
  optional, used only to stage approved drafts in the photographer's own drafts folder, never to
  send. Client-facing mail is always draft-only.
metadata:
  client:
    status: not yet configured
    photographer: "{{PHOTOGRAPHER}}"
    business_name: "{{BUSINESS_NAME}}"
    default_cadence_months: 12
    reach_out_lead_months: 2
    min_gap_days: 21
    cold_multiple: 1.5
    offers_new_hire_topup: true
    note: >
      reach_out_lead_months is the highest-leverage number here: it opens the outreach window
      before the anniversary so the refresh lands in the client's budget rather than after it is
      set. default_cadence_months is a starting point only — real clients range from 6 to 24 and
      each client's true rhythm goes in a per-row cadence_months. See
      references/cadence-and-timing.md before changing these.
  outreach:
    status: not yet configured
    sender_name: "{{SENDER_NAME}}"
    send_channel: draft-only
    note: >
      draft-only is not negotiable by default. Rebook mail is low-volume but high-stakes: it
      goes to your best clients, the ones who already paid, and a misfire costs the whole
      relationship. Draft, show, hand over. Do not change this without the photographer
      explicitly saying so.
  storage:
    status: configured
    backend: csv
    clients_file: "clients.csv"
    note: >
      One clients.csv for the whole business — one row per client company, not one folder per
      shoot. This skill is the portfolio view across every shoot the others tracked. Schema in
      references/state-schema.md. The CSV is the single source of truth.
  handoff:
    status: configured
    to: client-quote-builder
    note: >
      This skill stops at the raised hand. When a client says yes, set status to Interested and
      the actual quote is Client Quote Builder's job. If the photographer does not run that
      skill, Interested just means "quote them the way you normally would." Do not try to also
      be a quoting tool.
---

# Rebook Engine Skill

Turns a book of past clients into repeat bookings. It works out who is due for a refresh or a
new-hire top-up, keeps you from nagging the ones who aren't, ranks the ones who are so your
outreach hour goes where the money is, and drafts the re-engagement email.

Corporate headshot revenue is recurring and almost nobody works the list. A client shot a year
ago has new hires who need photos and a team whose photos have aged, and the repeat booking sits
there unclaimed because there is no system saying *who* to call *when* and *why*. That system is
the whole skill.

**This is a template.** Clone the folder per photographer, rename it, and fill in the `client`
and `outreach` blocks under `metadata` before first use. Any block still marked `not yet
configured` means setup is incomplete: run the setup steps below rather than working a list with
guessed timing.

> **Read [references/state-schema.md](references/state-schema.md) first, every time.** It
> defines clients.csv, the status cycle, and how to read the book back in a fresh session.
>
> **Read [LEARNINGS.md](LEARNINGS.md) first, every time, too.** It holds what past outreach
> taught — above all which offer your clients actually say yes to, which reshapes every draft.
>
> **Precedence when things disagree:** a real cadence recorded for a client (its `cadence_months`
> or a note in LEARNINGS.md) beats the configured default. The frontmatter config wins on
> everything else. state-schema.md wins on file structure. Flag conflicts rather than guessing.

---

## Setup (once per photographer)

1. Fill in the `client` and `outreach` blocks. Confirm `reach_out_lead_months` and
   `default_cadence_months` with the photographer — both change the timing of everything.
2. Build the client book. Two ways, covered in
   [references/importing-history.md](references/importing-history.md): import from existing shoot
   folders with `import_history.py`, or start `clients.csv` by hand from
   `examples/clients-sample.csv`. There is no database to build.
3. Confirm where the photographer works. On a machine with a writable disk `clients.csv`
   persists on its own. In a plain chat it does not, and the photographer has to download it at
   the end of a session and upload it at the start of the next. Say this once, plainly.

---

## Workflow A: Build or refresh the client book

Trigger phrases: "build my client list", "import my shoot history", "add a client".

1. If the photographer has run the sibling skills, import from their shoot folders:
   ```
   python3 scripts/import_history.py --shoots ./shoots --out clients.csv --dry-run
   ```
   Read the dry run, then drop `--dry-run` to write. It keeps the most recent shoot per company
   and never touches the relationship columns you maintain by hand.
2. Otherwise start `clients.csv` by hand. The only required columns are `company` and
   `last_shoot_date`; the rest sharpen timing and ranking over time.
3. Fill in `contact_name` and `contact_email` for anyone you might actually reach out to — the
   report can flag a due client, but no draft can go out without a contact.
4. Record any client's true cadence in their `cadence_months` the moment you know it. A board
   that refreshes every two years must not surface as due at 14 months.

---

## Workflow B: Run the report

Trigger phrases: "who should I rebook", "who's due", "which clients are overdue", "who can I
follow up with".

1. **Read [references/cadence-and-timing.md](references/cadence-and-timing.md) first.** It
   explains the buckets, why you reach out before the anniversary, and how suppression protects
   the relationship.
2. Run the report, passing the configured timing values:
   ```
   python3 scripts/rebook_report.py --clients clients.csv \
     --default-cadence 12 --lead-months 2 --min-gap-days 21 \
     --cold-multiple 1.5 --shortlist 5
   ```
   Add `--today YYYY-MM-DD` only for testing; live, it uses the real date.
3. **Read the `CALL THESE FIRST` shortlist.** That is the answer to "who this week" — the warm,
   high-value clients ranked by size. See [references/prioritization.md](references/prioritization.md).
4. **Read the flags.** Missing dates, unreadable dates, and nameless rows are all surfaced.
   A client with no usable `last_shoot_date` cannot be timed — fix the row, never guess the date.
5. If nobody is due, say so and stop. A quiet week is a real answer; manufacturing outreach to
   clients who aren't ready is exactly what this skill exists to prevent.

---

## Workflow C: Draft the outreach

Trigger phrases: "draft the rebook email", "write the refresh note", "reach out to [client]".

Read [references/outreach-templates.md](references/outreach-templates.md). Which template fits
depends on the client's bucket:

1. **Due-soon** → the plan-ahead note. Warm, low-pressure, aimed at their budget cycle.
2. **Due / overdue** → the refresh note, offering both the full refresh and the new-hire top-up.
3. **Lead with the top-up** for a client who might balk at a full reshoot — it is the easy yes
   and the best door-opener, if `offers_new_hire_topup` is on.
4. **Long overdue** → the reconnect, with the cadence framing dropped entirely and the door held
   open for a snooze.
5. Every draft uses `[CONFIRM: ...]` for anything not known — contact name, exact headcount, the
   number of new hires. Never invent a detail.
6. Approval gate. Every draft goes to the photographer. Client-facing mail is never sent from
   this skill. Offer `Gmail:create_draft` to stage it if they want it there.

---

## Workflow D: Log outreach and snooze

Trigger phrases: "I sent it", "mark that I contacted them", "they said not now".

1. Once the photographer confirms a message actually went out, set `last_contacted` to today.
   That suppresses the client for `min_gap_days` so the report won't resurface them next week.
2. If a client says "not now, later", set `status` to `Snoozed` and `next_action_date` to when
   they said. The report parks them until then, then re-surfaces them on their own.
3. If a client says a real no or has gone quiet after several tries, set `status` to `Declined`
   or `Dormant` — off the active rotation, not deleted.
4. Never mass-update. Logging is per-client and follows what actually happened, not what you
   wish had.

---

## Workflow E: Close the loop

Trigger phrases: "they booked", "we're doing the refresh", "close out [client]".

1. A client who says yes becomes `Interested`. The quote — pricing the refresh or the top-up,
   the contract — is [Client Quote Builder](https://github.com/bryanengel72/client-quote-builder)'s
   job, not this one. If the photographer doesn't run it, "Interested" just means quote them
   normally.
2. When the new shoot actually happens, set `last_shoot_date` to the new date and `status` back
   to `Active`. The clock resets and the client re-enters the cycle a year later. That reset is
   the engine working.
3. Record in LEARNINGS.md what converted: which offer they said yes to, and their true cadence
   if you learned it. After a few rounds this is what makes every future draft land.

---

## No-Fabrication Rule

Never invent a client, a shoot date, a headcount, or a contact. Every company is one the
photographer actually shot; the report refuses to time a client with no usable date rather than
guessing one, and refuses a row with no company name rather than inventing one. Never state a
message as sent when it was only drafted. Never present the default cadence as this client's real
rhythm. Use `[CONFIRM: ...]` for anything not known.

---

## Error Handling

| Error | Response |
|---|---|
| Config block still `not yet configured` | Stop and ask. Do not guess timing or sender details. |
| clients.csv missing at the start of a session | Expected in a plain chat between sessions. Ask for the upload. Never reconstruct the book from memory. |
| Client row has data but no company name | The report flags it. Get the real name; never invent one. |
| `last_shoot_date` missing or unreadable | The client can't be timed. Surface it, fix the row, never guess the date. |
| Date in a format other than YYYY-MM-DD | The script reads common US formats and flags the rest. Normalize the row. |
| A client due but no contact_name / email | Flag it. The report can surface them, but no draft goes out without a contact — get it first. |
| Client on a non-standard cadence surfacing wrong | Set their per-row `cadence_months`. Don't fight the default globally for one client. |
| Nobody is due | Say so and stop. Do not manufacture outreach. A quiet week is a real answer. |
| Same company appears twice after import | Import matches by name; a hand-renamed client won't match its folder. Merge the two rows by hand — the import's NEW list flags it. |
| Photographer wants the whole list emailed at once | Refuse the blast. The shortlist exists precisely so you contact a few of the right clients, not all of them. |
| Client contacted last week resurfacing | Check `last_contacted` is set. Suppression depends on it being logged when the mail went out. |
| Photographer wants rebook mail sent directly | Never send. Offer a Gmail draft and say plainly this skill drafts only. |
| A "yes" — client wants to book | Set status Interested and hand to Client Quote Builder. Don't try to quote here. |

---

## Full Workflow Checklist

- [ ] Config blocks filled in, none marked `not yet configured`
- [ ] Client book built — imported from shoot folders or entered by hand
- [ ] LEARNINGS.md read, the converting offer and any real cadences applied
- [ ] Report run with the script and the configured timing values, never eyeballed
- [ ] `CALL THESE FIRST` shortlist read — a few right clients, not the whole list
- [ ] Flags read: missing dates, nameless rows, missing contacts
- [ ] Bucket-appropriate draft written, top-up led where it fits
- [ ] `[CONFIRM: ...]` on every unknown; nothing invented
- [ ] Approval gate run before anything is staged or logged as sent
- [ ] `last_contacted` set to today only once the mail actually went out
- [ ] Snoozes recorded with a `next_action_date`; declines marked, not deleted
- [ ] Yes handed to Client Quote Builder; booked shoots reset last_shoot_date to restart the clock
- [ ] What converted recorded in LEARNINGS.md

---

## Reference Files

| File | When to Read |
|---|---|
| [references/state-schema.md](references/state-schema.md) | Read first, every time. clients.csv columns, the status cycle, reading state back in a fresh session. |
| [LEARNINGS.md](LEARNINGS.md) | Read first, every time (apply what converts) and after outreach (record it). Starts empty in a fresh clone. |
| [references/cadence-and-timing.md](references/cadence-and-timing.md) | Read at Workflow B before running the report. The buckets, the pre-anniversary window, per-client cadence, and suppression. |
| [references/prioritization.md](references/prioritization.md) | Read at Workflow B. The shortlist over the dump, how the ranking works, and the handoff to Client Quote Builder. |
| [references/outreach-templates.md](references/outreach-templates.md) | Read before Workflow C. The four rebook messages, the snooze acknowledgement, and the no-send rule. |
| [references/importing-history.md](references/importing-history.md) | Read at Workflow A. Bootstrapping clients.csv from sibling shoot folders, and the by-hand alternative. |

## Bundled Scripts

Standard library only. No pip install, no virtualenv.

| Script | Purpose |
|---|---|
| `scripts/rebook_report.py` | The timing and ranking brain. Reads clients.csv, sorts every client into not-yet / due-soon / due / long-overdue against their cadence, suppresses the recently-contacted and the snoozed, ranks the warm due clients by size into a `CALL THESE FIRST` shortlist, and flags data problems. Never writes a message. `--today` for testing; `--help` lists all options. |
| `scripts/import_history.py` | Bootstraps clients.csv from the `client-slug-YYYY-MM-DD` folders that Shoot Day Commander and Gallery Delivery Kit produce — most recent shoot per company, headcount from the roster — and merges non-destructively, never touching the relationship columns you keep by hand. `--dry-run` shows changes first. |
