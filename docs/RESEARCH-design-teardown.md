# Research: Design Teardown and Build Direction (Mark, received 29 Nov 2026)

The full document is Mark's Claude document "Clwydian Academy: Design Teardown and Build Direction
for the Salon and Education Sites" (document id `458ec6e8-2305-4cc1-87f9-d8b01a7746f2`). It was
pasted into the build session on 29 Nov 2026. This note records what the build takes from it.

## What binds the academy pages
- Organised by audience and by course. Home: one H1, four audience buttons (Start a career ·
  Develop as a stylist · Train my team · Apprenticeships), the next three CPD dates, the course
  families, "Learn in a working salon", an honest approval status, questions, contact.
- Courses: filter chips and cards; every course listed with JavaScript off.
- CPD calendar: a list grouped by month.
- Course page: who it is for, outcomes, dates, price and what is included, entry, assessment,
  progression, questions, one "Book a place" action.
- Navy header and footer, paper body, white cards, 4px cards and 2px buttons, a shadow on hover.
- One source for every fact: no page types its own duration or price.
- Not to copy: durations that disagree, brochures behind a form, overlay toolbars, numbers with
  no source.

## Where the research and Mark's approved plan differ — the plan wins
| Research | Plan of 29 Nov (approved, later) |
|---|---|
| Retire heather | Deep heather `#3C2848` is the accent |
| No gold buttons on navy | Academy buttons: heather on light, gold on navy |

## Built so far
`website/_src/design_academy.py` — home, courses, CPD calendar, in English and Welsh, on preview
builds only at `/design/academy/`. Checked by `scripts/academy_browser.mjs`.
