# Importing History

Two ways to fill `clients.csv`: import it from work you've already done, or type
it in. Neither is better; they just fit different photographers.

## Import from the sibling skills

If you've run Shoot Day Commander or Gallery Delivery Kit, you already have the
raw material on disk — one folder per shoot, named `client-slug-YYYY-MM-DD`, each
with a roster. `import_history.py` reads that history into a client book:

```
python3 import_history.py --shoots ./shoots --out clients.csv
```

For each shoot folder it pulls:

- **The date**, straight from the folder name (`...-2026-06-22`). Reliable, since
  both skills name folders this way.
- **The company**, from a `**Client:**` line in `shoot-day.md` or `delivery.md`
  if one exists, otherwise from the folder slug (`meridian-law` → "Meridian Law").
- **The headcount**, by counting the people marked photographed in `roster.csv`.

It keeps the **most recent** shoot per company — a client you've shot three times
becomes one row dated to the latest — and identifies a company by its folder slug,
not its display name, so "Meridian Law" and "Meridian Law LLP" from different
shoots don't split into two rows.

**Run it with `--dry-run` first** to see what it would add and change before it
writes anything.

## It never overwrites your relationship data

The import owns exactly four things: `company`, `last_shoot_date`, `headcount`,
`shoot_type`. Everything else in `clients.csv` — the contact, the status, the
cadence, the value, the notes, the snooze dates — is the relationship you've built
by hand, and re-running the import leaves all of it untouched. It only ever moves
`last_shoot_date` forward when it finds a newer shoot, and adds companies it
hasn't seen.

So the healthy rhythm is: import once to bootstrap, add your contacts and notes by
hand, and re-import whenever you've done new shoots to roll the dates forward.

## One caveat: matching on re-import is by name

When re-importing into an existing `clients.csv`, the script matches a folder's
company against your existing rows **by company name**. If you renamed a client by
hand — the folder says "Meridian Law" but you typed "Meridian Law LLP" in the CSV
— the import won't recognise them as the same company and will add a second row.
That's why every import prints a `NEW` list: scan it, and if you see a duplicate of
a client you already have, merge the two rows by hand. The script won't guess that
two differently-spelled names are the same company, because guessing wrong would
corrupt the book silently, and a visible duplicate you can fix is the safer
failure.

## Or just type it in

`clients.csv` is a spreadsheet. A photographer with no prior skill folders — or
years of history that predate them — can open it in Excel, Numbers, or Sheets and
enter their clients directly. The only two columns that have to be there to start
are `company` and `last_shoot_date`; the rest can fill in over time. See the
column list in [state-schema.md](state-schema.md), and there's a ready-to-edit
starter in `examples/clients-sample.csv`.

Typing in even a rough history is worth an afternoon: a photographer who has been
shooting corporate work for five years and has never once systematically rebooked
is sitting on a book of warm clients, and the first run of the report usually
surfaces several who are overdue and would say yes to a call.
