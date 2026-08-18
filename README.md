# Rebook Engine

A Claude Skill that turns a book of past clients into repeat bookings. It works
out which clients are due for an annual refresh or a new-hire top-up, reaches out
*before* the anniversary so it lands in their budget, keeps you from nagging the
clients who aren't ready, ranks the ones who are so your scarce outreach hour goes
where the money is, and drafts the re-engagement email.

Companion to [Shoot Day Commander](https://github.com/bryanengel72/shoot-day-commander),
[Gallery Delivery Kit](https://github.com/bryanengel72/gallery-delivery-kit), and
[Client Quote Builder](https://github.com/bryanengel72/client-quote-builder). It
bootstraps its client list straight from the shoot folders the first two produce —
and hands a warm "yes" to the third to quote. It also works standalone from a
plain CSV you type in.

Corporate headshot revenue is recurring and almost nobody works the list. A client
you shot a year ago has new hires who need photos and a team whose photos have
aged, and the repeat booking sits there unclaimed because nothing tells you *who*
to call *when*, and *why*. That's the whole skill.

**No database. No connectors. No pip install.** State lives in one `clients.csv`
you own.

## Install

You do not need to know how to code, and you do not need to open a terminal.

### Step 1 — Download the skill

**[Download rebook-engine.zip](https://github.com/bryanengel72/rebook-engine/releases/latest/download/rebook-engine.zip)** — one file, about 40 KB.

**Leave it zipped for now.** Do not double-click it yet. Which path you take
next decides whether you unzip it at all.

> Ignore the blue **`<> Code`** button at the top of this page. That gives you a
> folder with `-main` stuck on the end of the name, which Claude will not find.
> Use the download link above instead.

### Step 2 — Add it to Claude

Two ways. **Path A is easier.** Pick one, not both.

---

#### Path A — Upload it (Claude web or desktop app)

Nothing gets installed on your computer. Four clicks:

1. In Claude, open **Customize → Skills**.
2. Click **Add**.
3. Choose **Upload a skill**.
4. Pick the `rebook-engine.zip` you just downloaded — still zipped.

It appears in your skills list with a switch beside it. Make sure the switch is
on.

**One setting to check first.** Skills need code execution turned on. Open
**Settings → Capabilities** and switch on **Code execution and file creation**.
Available on Free, Pro, Max, Team and Enterprise plans.

---

#### Path B — Drop the folder in (Claude Code)

If you run Claude Code on your own machine, it reads skills from a folder
instead.

Double-click the ZIP to unzip it. You get a folder called **`rebook-engine`** —
correctly named already, nothing to rename.

**On a Mac**

1. Open **Finder**.
2. In the menu bar, click **Go**, then **Go to Folder...**
   (or press `Shift` + `Command` + `G`).
3. Type this exactly and press Return:

   ```
   ~/.claude/skills
   ```

4. Drag your `rebook-engine` folder into the window that opens.

If it says the folder does not exist, go to `~/.claude` instead, create a new
folder inside it named `skills` (all lowercase), and drag the folder into that.

**On Windows**

1. Open **File Explorer**.
2. Click the address bar at the top, type this exactly, and press Enter:

   ```
   %USERPROFILE%\.claude\skills
   ```

3. Drag your `rebook-engine` folder into the window that opens.

If that folder does not exist, go to `%USERPROFILE%\.claude`, create a folder
named `skills`, and drag `rebook-engine` into that.

You should end up with `SKILL.md` sitting directly inside the folder:

```
.claude/skills/rebook-engine/SKILL.md
```

Then quit Claude and open it again — it only looks for new skills at startup.

### Already comfortable with a terminal?

```bash
git clone https://github.com/bryanengel72/rebook-engine.git
cp -r rebook-engine ~/.claude/skills/
```

### What you need on your computer

Python 3.8 or newer, and nothing else — no libraries to install, no accounts to
create. Python is already on every Mac. On Windows, if Claude tells you Python is
missing, get it from [python.org/downloads](https://www.python.org/downloads/)
and tick **"Add Python to PATH"** on the first screen of the installer.

## Try it in thirty seconds

Just talk to Claude:

> Using the Rebook Engine examples folder, tell me which of my clients are due for
> a rebook and who I should call first.

The sample `clients.csv` is rigged to show every case: clients overdue, clients in
the plan-ahead window, one snoozed, one on a two-year cadence, one gone cold, one
you contacted last week. Watch it sort them and hand you a shortlist.

From a terminal:

```bash
cd examples
python3 ../scripts/rebook_report.py --clients clients-sample.csv --today 2026-08-18
```

## Setup

Ask Claude:

> Open the Rebook Engine SKILL.md and walk me through setting it up for my studio.

Or open `SKILL.md` in any text editor and fill in the `client` and `outreach`
blocks. Two values decide the timing of everything:

- **`reach_out_lead_months`** (default 2) opens the outreach window *before* a
  client's anniversary, so the refresh lands in their budget instead of after
  it's set. This is the highest-leverage number in the skill.
- **`default_cadence_months`** (default 12) is a starting point only. Real clients
  range from 6 to 24 months — record each client's true rhythm in their own
  `cadence_months` and the report respects it.

Then build your client book: import it from your existing shoot folders, or type
it in. See `SKILL.md` and `references/importing-history.md`.

## How state works

One file, and it's different from the sibling skills: **one row per client
company**, across every shoot you've done, not one folder per shoot.

```
rebook/
└── clients.csv     ← the whole book of business
```

`clients.csv` carries the last shoot date (which starts the rebook clock), the
contact, the cadence, and a status that cycles Active → Contacted → Interested →
Booked → Active as clients rebook. Open it in Excel, Numbers, or Sheets and edit
by hand any time.

If you run Claude on a machine with a writable disk, it persists on its own. In a
plain chat it does not, so download `clients.csv` at the end of a session and
upload it at the start of the next.

## Two guarantees the skill enforces

**Nothing is sent.** Every message is drafted and handed to you. Rebook mail is
low-volume but high-stakes — it goes to your best clients, the ones who already
paid — so a misfire costs the relationship. Draft, review, send it yourself.

**Your best clients don't get nagged.** The report actively suppresses anyone you
contacted too recently or who asked you to circle back later, and it refuses to
blast the whole list. The entire design is about contacting a *few of the right
clients at the right time*, not everyone at once.

## Scripts

| Script | What it does |
|---|---|
| `scripts/rebook_report.py` | The timing and ranking brain. Sorts every client into not-yet / due-soon / due / long-overdue against their cadence, suppresses the recently-contacted and snoozed, and ranks the warm due clients into a "call these first" shortlist. Never writes a message. |
| `scripts/import_history.py` | Builds `clients.csv` from the `client-slug-YYYY-MM-DD` folders Shoot Day Commander and Gallery Delivery Kit produce — most recent shoot per company, headcount from the roster — merging non-destructively so your hand-kept columns survive. `--dry-run` shows changes first. |

Both take `--help`.

## A note on client data

`clients.csv` is your whole book of business — company names, contacts, emails,
what they paid. The bundled `.gitignore` excludes `clients*.csv`, `shoots/`, and
report output for exactly that reason. If you fork this for your own use, keep
those rules. `LEARNINGS.md` also becomes client data once you've run real outreach
through it.

## License

MIT. See [LICENSE](LICENSE).
