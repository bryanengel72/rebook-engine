# Outreach Templates

## The no-send rule

Every message here is drafted and handed to the photographer. This skill never
sends. These go to your best clients — people who already paid you and whose
goodwill is worth more than any single booking — so a misfire lands exactly where
it hurts most. Draft it, show it, let the photographer send it in their own voice
from their own inbox. `Gmail:create_draft` can stage it in their drafts if they
want it there.

Use `[CONFIRM: ...]` for anything not actually known — a contact name, the exact
headcount, when they last shot. Never invent a detail to make a sentence flow.

## What every rebook message needs

Three things, or it reads as a form letter:

1. **A specific reason it's landing now** — "coming up on a year since we shot your
   team", not "just checking in". The timing *is* the message.
2. **A concrete, small next step** — a date to hold, a half-day option, a "reply
   and I'll send times". Not "let me know if you're interested", which asks the
   client to do the work.
3. **The relationship** — these are not cold leads. Reference the last shoot, the
   coordinator you worked with, something real. One warm line beats three
   professional paragraphs.

## 1. Due-soon — the plan-ahead note

For a client inside the window but not yet overdue. The whole point is to catch
their budget before it's set. Warm, low-pressure, helpful.

> Subject: [Company] headshots — planning ahead for [year/quarter]
>
> Hi [contact],
>
> It's coming up on a year since we did the [Company] team ([month] last year), so
> I wanted to reach out before your planning locks in for [next quarter] rather
> than after.
>
> A couple of options whenever you're ready:
> - A full refresh of the team, same as last time.
> - Or just a short session for anyone who's joined since — usually a half-day,
>   easy to slot in.
>
> No rush at all — mostly flagging it now so it's easy to budget if you want it. Happy
> to hold a tentative date if that helps.
>
> [Sender name]

## 2. Due / overdue — the refresh note

Past the anniversary, relationship still warm. You can be more direct: the reason
is obvious and true.

> Subject: Time to refresh the [Company] headshots?
>
> Hi [contact],
>
> It's been about [N] months since we shot the [Company] team, and headshots
> usually start to feel dated around the [role changes / new hires / rebrand] mark
> — so I wanted to check whether a refresh is on your radar for this year.
>
> Two ways we could go:
> - **Full refresh** — reshoot the team so everyone's current again.
> - **New-hire top-up** — just the [N new] people who've joined since [month].
>   Shorter day, smaller lift, gets everyone matching.
>
> Plenty of clients start with the top-up and fold in the full refresh later. Want
> me to send a couple of dates for either?
>
> [Sender name]

## 3. New-hire top-up — the easy-yes opener

When the top-up should lead — a client who might balk at a full reshoot but can
easily say yes to covering the new folks. Often the best door-opener of the three.

> Subject: Quick top-up for the new [Company] folks?
>
> Hi [contact],
>
> You've almost certainly added a few faces since we shot the team last [month] —
> want me to come grab headshots of the new hires so everyone in the directory
> matches?
>
> It's usually a half-day or less depending on numbers, same setup and look as last
> time so they blend right in. If you can tell me roughly how many, I'll send a
> date and a quick quote.
>
> [Sender name]

## 4. Long overdue — the reconnect

Past `1.5×` the cadence, the relationship has cooled and "time for your annual
refresh!" would be absurd — it's been closer to two years. Drop the cadence framing
entirely and just reconnect like a human.

> Subject: Been a while — [Company] headshots
>
> Hi [contact],
>
> It's been a couple of years since we worked together on the [Company] headshots,
> and you crossed my mind — I'd guess the team's changed a fair bit since then.
>
> No agenda beyond saying hello and letting you know I'm here if refreshed headshots
> would be useful, whether that's the whole team or just the new faces. If the
> timing's not right, no worries at all — just reply and tell me to check back later
> and I will.
>
> [Sender name]

That last line matters: it invites the snooze. A client who says "try us in the
spring" is worth far more than one you never hear from — set their
`next_action_date` and they come back around on their own.

## 5. Snooze acknowledgement

When a client says "not now, later", close the loop so they know you heard it and
won't pester them.

> Hi [contact],
>
> Got it — I'll check back around [month/quarter]. Thanks [contact], talk then.
>
> [Sender name]

Then set `status` to `Snoozed` and `next_action_date` to when they said. The report
does the remembering.

## The approval gate

Every draft goes to the photographer before it goes anywhere. Rebook mail is
low-volume but high-stakes — it's the difference between a client who books again
every year and one who quietly stops replying. Draft, show, hand over. Set
`last_contacted` to today only once the photographer confirms it actually went out.
