# Prioritization: the shortlist, not the dump

A photographer has maybe an hour a week for outreach. A book of forty clients,
eight of them due, does not need forty emails — it needs the photographer to know
which three to write *this* week. The report's job is to hand them that shortlist,
ranked, so the scarce hour goes where the money is.

## Why ranking matters more than it looks

Left to a raw list, the temptation is to work it top to bottom, which usually
means alphabetical, which means a 6-person one-off gets the same attention as a
42-person annual client worth eight times as much. That is how the big fish waits
while you email the minnows. Ranking fixes the order so the highest-value warm
clients get reached while they are still warm.

## How the report ranks

Two things decide the order:

1. **Bucket first.** Warm-overdue (`due`) clients come before the plan-ahead
   (`due-soon`) window, which comes before the cold `long-overdue` tail. A client
   whose photos are visibly a year old is a hotter conversation than one you are
   contacting purely to plan ahead.

2. **Size within the bucket.** Inside each bucket, biggest first — by `value` if
   you record it, otherwise by `headcount` as a stand-in. The `CALL THESE FIRST`
   list at the bottom of the report collapses the two warm buckets into a single
   ranked shortlist, capped by `--shortlist` (default five).

Keep the size signal consistent. If you fill `value` for some clients and only
`headcount` for others, the ranking is mixing dollars and people and the order
gets rough. Pick one — real invoice value is better if you have it — and use it
across the book.

## Likelihood is a judgment, not a formula

The report deliberately does **not** invent a probability-of-booking score. It
could multiply value by some made-up likelihood and hand you a confident number,
but that number would be fiction, and you would stop trusting the list the first
time it ranked an obvious dud at the top.

What actually predicts a yes is stuff you know and the CSV only partly captures:
a client who has rebooked before is far likelier than a one-off; a warm
coordinator who liked working with you beats a cold procurement contact; a company
that just raised a round or is hiring hard has budget and need. Read the shortlist
with that knowledge and reorder it by hand when you know something the columns do
not. The tool ranks by what it can measure and leaves the judgment to you.

## The handoff: when a rebook turns into a booking

The moment a client says "yes, let's talk," this skill's job is nearly done. Set
their `status` to `Interested`, and the actual quote — pricing the refresh, the
top-up, the contract — is [Client Quote
Builder](https://github.com/bryanengel72/client-quote-builder)'s job, not this
one. Rebook Engine gets the warm client to raise their hand; Client Quote Builder
closes the booking; and when the shoot happens, `last_shoot_date` resets and the
client re-enters this cycle a year later. Each skill owns one leg of the loop.

If the photographer does not run Client Quote Builder, that is fine — "Interested"
just means "draft them a quote the way you normally would." The point is that
Rebook Engine stops at the raised hand and does not try to also be a quoting tool.

## What a good weekly rhythm looks like

Run `rebook_report.py`, read the `CALL THESE FIRST` list, write the two or three
drafts, log them with today's date in `last_contacted`, and stop. Next week the
people you contacted are suppressed, new clients have crossed into the due window,
and the shortlist has refreshed itself. The engine only works if it is run little
and often — a book worked once a quarter is a book half-forgotten.
