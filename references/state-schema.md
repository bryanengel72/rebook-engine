# State Schema: Rebook Engine

One file, `clients.csv`, and it is different in kind from the other skills in
this family. Shoot Day Commander and Gallery Delivery Kit keep one folder per
shoot. This one keeps one row per **client company**, across every shoot you have
ever done, because a rebook is a decision about a relationship, not about a single
day's work.

```
rebook/
└── clients.csv     ← one row per client company, the whole book of business
```

No database, no connectors. A plain CSV you open in Excel, Numbers, or Sheets and
edit by hand whenever you want. This is a lightweight CRM the photographer owns
outright, not a system they log into.

## clients.csv

| Column | Filled by | What it does |
|---|---|---|
| `company` | You (or import) | The client company. The identity of the row. Never invented. |
| `contact_name` | You | Who you actually talk to. The coordinator, the office manager, the HR lead. |
| `contact_email` | You | Needed before any outreach can be drafted. |
| `last_shoot_date` | You or import | `YYYY-MM-DD`. **The single most important field** — it starts the rebook clock. |
| `shoot_type` | You or import | "Corporate headshots", "executive portraits", "team refresh". Colours the offer. |
| `headcount` | You or import | People last time. Drives the new-hire top-up framing and the priority ranking. |
| `cadence_months` | You | How often *this* client refreshes, if not the business default. Some do 18 or 24. |
| `value` | You | What the last booking was worth. Used to rank who gets your scarce outreach hour. |
| `status` | You | Where this client sits in the rebook cycle. Values below. |
| `last_contacted` | You | `YYYY-MM-DD` of your last outreach. Suppresses them so you don't nag. |
| `next_action_date` | You | `YYYY-MM-DD`. A snooze: "circle back in Q4". The report parks them until then. |
| `notes` | You | Anything. "Prefers email", "went in-house", "new coordinator as of March". |

A minimal row is two columns: `company` and `last_shoot_date`. Everything else
sharpens the timing and the ranking, and can be filled in over time.

## The status values, and the cycle they describe

`status` tracks where a client sits in the rebook loop. The loop is the whole
point, so it is worth seeing as a cycle rather than a list:

```
   Active ──due──▶ Contacted ──reply──▶ Interested ──▶ Quoted ──▶ Booked
     ▲                  │                    │                        │
     │                  ▼                    ▼                        │
     └──────── shot again, clock resets ◀── Snoozed / Declined ◀──────┘
```

| Status | Meaning | In the report |
|---|---|---|
| `Active` (or blank) | In the book, not currently in an outreach attempt. | Surfaced when due. |
| `Contacted` | You have reached out, waiting to hear back. | In flight — suppressed from fresh outreach, shown in the pipeline. |
| `Interested` | They replied yes-ish. Hand to Client Quote Builder. | In flight. |
| `Quoted` | A quote is out. | In flight. |
| `Booked` | The next shoot is on the calendar. | In flight until it happens. |
| `Snoozed` | "Not now." Set `next_action_date` to when they said. | Parked until that date, then re-surfaces. |
| `Declined` | A real no, or gone in-house. | Off the active rotation; occasional soft re-approach only. |
| `Dormant` | Went cold after several tries. | Same as declined. |

**When a rebook closes, the cycle resets.** The new shoot happens, you set
`last_shoot_date` to the new date and `status` back to `Active`, and the clock
starts again. That reset is the skill working — a client who cycles Active →
Booked → Active every year is exactly what this exists to produce.

## Reading state back in a fresh session

`clients.csv` is the whole memory. On a machine with a writable disk it persists
on its own. In a plain chat it does not, so download it at the end of a session
and upload it at the start of the next. Never reconstruct the client book from
memory or from earlier in the conversation — a half-remembered list is how a good
client gets contacted twice or missed entirely.

## Where the data comes from

Two ways in, covered in [importing-history.md](importing-history.md):

1. **Import** from the shoot folders Shoot Day Commander and Gallery Delivery Kit
   already produced — `import_history.py` reads them into `clients.csv`.
2. **By hand** — it is just a spreadsheet. A photographer with no prior skill
   folders can type their client history straight in and start from there.
