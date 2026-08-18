# Cadence and Timing

This is the brain of the skill. Getting the timing right is the whole difference
between a rebook engine and a spam cannon.

## The one rule that matters most: reach out *before* the anniversary

The instinct is to wait until a client's photos are a year old and then say "time
for a refresh." That is too late, and here is why: corporate refreshes come out
of an annual budget, and budgets are planned in advance. A client who hears from
you at month ten or eleven can slot the refresh into next quarter's plan. A client
who hears from you at month thirteen has already set the budget without you in it,
and now your refresh is an unplanned expense they defer to "sometime."

So the outreach window **opens before the cadence, not at it.** The default is to
start talking two months early. That is what `--lead-months` controls, and it is
the highest-leverage number in the whole skill.

## The buckets, and what each one means

For a client with cadence `C` months and `L` months of lead, `rebook_report.py`
sorts by how many whole months it has been since the last shoot:

| Months since | Bucket | What it means | How to treat them |
|---|---|---|---|
| `< C − L` | **not yet** | Too early. Their photos are still current. | Leave alone. Contacting now is noise. |
| `C − L` to `< C` | **due soon** | The plan-ahead window. | The ideal moment. Frame it as helping them budget. |
| `C` to `< C × 1.5` | **due** | Past the anniversary, photos visibly aging, relationship still warm. | The hottest targets. Clear reason, easy conversation. |
| `≥ C × 1.5` | **long overdue** | The relationship has cooled. | A softer re-approach, lower yield. Not a "you're overdue" nag. |

The `1.5×` boundary is `--cold-multiple`. Past it, a breezy "time for your annual
refresh!" reads as absurd — it has been closer to two years — so the tone has to
change to a genuine reconnect. See [outreach-templates.md](outreach-templates.md).

## Cadence is not one number

Twelve months is a sensible default and wrong for plenty of clients:

- A fast-growing startup churns staff and may want a refresh every **6 months**,
  mostly to cover new hires.
- A law firm or a board refreshes executives every **18 to 24 months** — the
  faces do not change and neither does the need very often.
- Some clients only ever shoot when they rebrand.

So `cadence_months` is a per-client column that overrides the business default.
Set it the moment a client tells you their rhythm, and the report respects it —
Summit Advisory on a 24-month cadence will not surface as "due" at 14 months just
because everyone else is on 12.

## The two reasons to reach out, and they are different offers

A client past their cadence has two distinct things you can sell them, and
conflating them weakens both:

1. **The annual refresh** — reshoot the team (or the people whose photos have
   aged) so the whole set is current again. The bigger booking.
2. **The new-hire top-up** — a short session, often a half-day, for *just* the
   people who joined since last time. A much smaller ask, a much easier yes, and
   frequently the better opener: it gets you back on site, and the full refresh
   conversation happens naturally once you are there.

The top-up is the foot in the door. For a client who might balk at "reshoot all
forty," "let's grab the eleven new folks" is an easy calendar hold. Which offer
leads depends on the client, and it is a judgment the photographer makes — but the
report gives both framings so the choice is theirs, not the tool's.

## Suppression: the part that protects the relationship

These are your best clients. They already paid you, they already like the work.
The fastest way to wreck that is to email them "time to rebook!" every few weeks.
So the report actively holds people back:

- **Recently contacted.** Anyone with a `last_contacted` inside `--min-gap-days`
  (default 21) is suppressed — an attempt is already in flight, give it air.
- **Snoozed.** A `next_action_date` in the future parks the client entirely until
  that date. "Circle back in Q4" means silence until Q4, then they re-appear on
  their own.
- **In flight.** A client mid-conversation (`Contacted`, `Interested`, `Quoted`,
  `Booked`) is not surfaced for fresh outreach.

A quiet week is a real answer. If nobody is due, the report says so, and the right
move is to do nothing rather than manufacture a reason to email a good client.

## What "due" is measured from

Always from `last_shoot_date` — the last time you actually photographed them, not
the last time you emailed them, and not the delivery date. If a client was shot in
June and the gallery went out in August, the clock starts in June, because June is
when the photos started aging.
