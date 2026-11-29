# Coder plan: design rebuild of the salon and academy sites

Date: 29 November 2026. From: web designer (Claude). Approver: Mark (project manager).
Status: APPROVED by Mark, 29 Nov 2026. Start at round D0. Work on branches and Vercel previews only. No push to main and no production deploy until Mark says "push".

This plan replaces the visual direction in DESIGN-BRIEF-academy-salon-showcase-2026-11-19.md. The page list, guards and standing rules from the 17, 19 and 24 November briefs still apply unless this plan says otherwise.

## 0. Mark's decisions, 29 Nov
- Yes to bold Archivo display type, the editorial monochrome salon, the educ8-style academy and the booking restyle.
- Heather stays as Clwydian's brand accent, darkened: Deep heather #3C2848. Same hue as the old heather #574463, darker and richer.
- Fixed appointment start times.
- No photo shoot yet. Build with the photos approved on 19 Nov. No hero video for now; build the hero so a video can be dropped in later.

## 1. Why the plan changes
Mark's verdict on the PR #3 preview: it has none of the Toni&Guy quality, and the type is not bold. He wants the salon to read as a high-end fashion salon and the academy to showcase courses and CPD the way educ8training.co.uk does. Two research documents (a Toni&Guy/Sassoon/Rush teardown with a self-audit checklist, and a type, colour, educ8 and component study) feed this plan. Neither saw the PR #3 preview or confirmed Toni&Guy's or educ8's fonts and motion from live CSS, so check anything visual in a browser.

## 2. Rulings where the research disagreed
- Headings: heavy grotesque, uppercase. Fraunces is retired from headings.
- Palette: ink, paper and white dominate; Deep heather #3C2848 is the brand accent.
- Body text 19px, to match the booking journey.
- Buttons 56px high; never below the engine's 54px.
- Interim photos: the Charlotte Eleanor photos Mark approved on 19 Nov, renamed and regraded.
- Fixed booking start times.
- Reviews, counters and brand logos only when real and permitted; leave the blocks out until then.

## 3. Design system (build this first)

Type
- Display: Archivo variable (SIL OFL, free, self-hosted woff2). Weight 800–900, condensed width for the largest sizes.
- Body: Inter variable (already in use). No third typeface.
- display-xl (hero): clamp(3.5rem, 7vw + 1rem, 7.5rem) desktop, 3rem mobile. Archivo 900, width 70, line-height 0.92, uppercase.
- display-l (H1): clamp(2.75rem, 4vw + 1rem, 4.75rem), 2.5rem mobile. Archivo 850, width 75, line-height 0.95, uppercase.
- h2: 2.5rem / 2rem. Archivo 800, line-height 1.05.
- h3: 1.75rem / 1.5rem. Archivo 700, sentence case.
- eyebrow/label: 0.9375rem. Inter 700, uppercase, +0.12em.
- body: 1.1875rem (19px). Inter 400, line-height 1.6, 60–75 characters.
- price: 1.5rem / 1.375rem. Inter 700, tabular numerals.
- button: 1.0625rem. Archivo 800, uppercase, +0.08em.
Rules: headings sentence case in HTML, uppercased in CSS. Uppercase only for headings of eight words or fewer and labels; never body, prices or form labels. Welsh: lang="cy", hyphens: auto, text-wrap: balance, overflow-wrap: anywhere on display text. Glyph test before anything else: render "Ŵŷ âêîôû ïë ẁẃẅ ỳý — Gwasanaethau Trin Gwallt a Barbwro" in Archivo and Inter; if any glyph falls back, stop and report. Preload the display font only; font-display: swap; total font payload 150 KB or less.

Colour
- --ink #0B0B0C: text, salon dark surfaces, primary salon buttons
- --paper #F5F2EC: page background
- --white #FFFFFF: cards, salon background
- --grey-700 #4A4A4A: secondary text
- --heather #3C2848: the brand accent (logo, eyebrows and links on light, active and current states, academy primary buttons, one accent band per page)
- --heather-tint #EDE8F1: tag and panel backgrounds
- --gold #C9A96E: rules and labels on dark (ink, heather, navy). Never text on a light background
- --bronze #7A5C2E: gold-family text on light, small amounts
- --navy #14213D: academy header and footer
- --error #B3261E: form errors, with icon and text
Calculated contrast (re-measure in the build): white on heather 13.2:1; heather on paper 11.8:1; gold on heather 5.9:1 (labels only); ink on heather tint 16.3:1.
- Retire the old #574463 everywhere: CSS tokens, the seal and favicon generator (gen_assets.py), touch icon and OG image. Regenerate those assets.
- Salon: ink, paper and white carry the page; heather once per screen at most. Academy: navy structures the page; heather marks what is interactive or current.
- check_claims.py must still ban #4e1622. Add a guard that fails if #574463 reappears; watch it fail first.

Shape, spacing, motion
- Salon: square corners, no shadows. Section padding 96px desktop, 64px mobile.
- Academy: 4px card corners, 2px buttons, light card shadow that lifts on hover. Section padding 80px / 56px.
- 12-column grid, 1320px content width, full-bleed media to 1920px.
- Motion: 120ms hovers, 200ms menus, 400ms scroll reveals, one 700ms hero entrance. No parallax, no autoplaying carousels. All off under prefers-reduced-motion.
- Icons: inline SVG line icons, practical info only. No icon library.

Buttons
- Salon primary: ink fill, white text, 56px. Hover inverts. Secondary: 2px ink outline.
- Academy primary: heather fill, white text on light; gold fill with navy text on navy.
- One primary action per screen. "Book" in the same place on every page, never animates.

## 4. Shared components (build once, both sites)
1. Header: logo, nav, Book button far right. Transparent over hero, solid after scroll.
2. Mega-menu: image tiles, uppercase label plus short tagline. Disclosure pattern, closes on Esc.
3. Hero: full-bleed image, eyebrow, H1, one line, two buttons. Separate 16:9 and 4:5 crops. Ready for a muted looping video later (2.5 MB max, poster, pause button).
4. Mobile sticky Book bar after the hero leaves the screen; must not hide focused elements.
5. Trust strip, service tile (4:5, "from" price, arrow), numbered steps, split row, image band.
6. Price matrix: table on desktop, stacked cards with a Level 2 / Level 3 switch on mobile.
7. Course card and filter set.
8. FAQ with <details>; before/after slider driven by a range input with button alternatives; scroll-snap review strip, no autoplay.
9. Arrival block: address, sessions, free parking, access, static map image linking out.
10. Footer.
No new dependencies. Engine CSP is script-src 'self': no CDN players, no embedded maps.

## 5. Salon pages
Mood: editorial, monochrome, few words. Barbering is an inverted band (ink background, white type, gold hairlines), same system.
- /salon/: hero, trust strip, choose your level (two cards), four service tiles, how it works (three steps), barbering band, the salon, learner work teaser, arrival block, closing Book band.
- /salon/services/: anchor tabs; one table per category with Service, Level 2, Level 3, Time to allow; notes block; rows deep-link to booking.
- /salon/barbering/: inverted hero; Hair / Beard / Shave menus with price and duration.
- /salon/how-it-works/: supervision, time to allow, patch test, what to wear.
- /salon/models/: three cards (salon client books online; assessment and creative models enquire); short enquiry form.
- /salon/visit/: arrival block in full.
- /salon/policies/: deposit, cancellation, adults only, patch test.
- /work/: as briefed 19 Nov, restyled.
Rules: keep slugs already built on PR #3; Welsh mirrors at /cy/ with the same layout. Home H1 seven words or fewer, no stats strip or paragraph above the fold. Photos: the 19 Nov set, renamed, one grade, cropped to ratio; group stock shot off the salon hero. Business park as a selling point (purpose-built training salon, free parking at the door, A55 access); confirm each fact before publishing. Reviews, logos and counters left out until real. Prices: Level 3 at stylist rates, Level 2 about 20–25% below, marked as placeholders until Mark signs off. Levels shown, never learner names. Adults only.

## 6. Academy pages
Mood: educ8 clarity with the same bold type. Navy header and footer, paper body, white cards, heather for what is interactive.
- Home: H1 plus four audience buttons (Start a career, Develop as a stylist, Train my team, Apprenticeships), next three CPD dates, course families, "Learn in a working salon", honest approval status, FAQ.
- Courses: filter set and card grid.
- CPD calendar: list grouped by month (date, course, length, price, places, Book) with filter chips.
- Course detail: who it's for, outcomes, dates table, price and inclusions, entry, assessment, progression map, FAQ, Book or Ask.
- For salons: team CPD, team rates, apprenticeship routes, enquiry. Nav label must not be confused with the salon section.
- Apprenticeships, Contact: restyled.
Rules: one data source (extend cpd-2027.json, add a courses file beside it); never retype dates or prices into HTML. Static HTML first, JavaScript only adds filtering; with JS off every course is listed. Filters: who it's for, type, length, day, price band; result count announced politely; filter state in the URL. Card: tag, title, one-line outcome, duration, next date, price, seat status ("N places left" only if live). No gated brochures, no overlay toolbar, no unsourced statistics. All existing claim rules hold.

## 7. Booking subdomain
- Same header, fonts, colours, buttons and footer as the main site; logo links back.
- Steps: Service, Learner level, Session, About you, Deposit, Confirmation.
- Fixed start times: the Session step shows two or three large buttons per day, not a slot grid. Times live in the tenant config; 9:30 and 13:30 as placeholders. Check how fixed starts sit with the feasibility rule and report before changing anything fenced.
- Every step: progress, running summary (service, level, price, time), Back that keeps answers.
- Engine already accepts ?service= and ?package= on /book/; check whether a level can be passed before building price-row links that rely on it.
- Keep the 19px, 54px, Continue-never-disabled floor. No account, no third-party hand-off, no learner names, no level offered that nobody can deliver.

## 8. Rounds and acceptance
- D0: run the twelve-point self-audit on PR #3 (below). Screenshots at 390px and 1440px of salon home, services and booking steps 1–3. One line per item in RELAY.
- D1: tokens and fonts with Deep heather. One specimen page, English and Welsh: type scale, colours, buttons, a hero and a price row. Glyph test passes; no overflow at 320/768/1440/1920; send the preview URL. Mark approves the specimen before D3.
- D2: shared components (can run while Mark reviews D1). Keyboard, reduced motion, JS-off where stated.
- D3: salon pages. Self-audit passes; check_claims and check_links pass.
- D4: booking restyle and fixed start times. No visible change of site from /salon/ to booking; engine tests and harnesses green.
- D5: academy home, courses, CPD calendar, course detail. Every date and price traced to the data file.
- D6: Lighthouse 95+, axe clean, keyboard pass, 200% zoom, Welsh layouts. Results recorded.
Ways of working: branch work and Vercel previews only; salon switch off in production; BOOKING_OPEN unset. No push to main and no production deploy until Mark says "push". Failing test or guard first. Append to RELAY after each round. List new Welsh strings for review.

Self-audit checklist for D0 (one line each):
1. Charlotte Eleanor's mobile sections are gone (areas, vans, "at your door", travel).
2. Salon pages share the academy header and footer; the salon's nav label can't be confused with "For Salons".
3. book.clwydianacademy.co.uk uses the same fonts, palette, header and footer as the main site.
4. One image grade across the salon pages; no group stock shot in the salon hero.
5. Hero is full-bleed, H1 of 7 words or fewer, two buttons, no stats strip or long paragraph above the fold.
6. Book is visible on every screen: header button and sticky mobile bar.
7. Prices shown by level with time to allow; placeholders clearly marked.
8. Every Book link reaches the engine and service links open the right service; check_links passes.
9. No learner names; adults only and the patch-test rule are stated.
10. No overflow from 320 to 1920px; every image has width and height.
11. Moving content has a pause control; reduced motion honoured.
12. Welsh pages have the same layout as English, not a reduced one.

## 9. Still open for Mark (none blocks D0–D2)
1. Salon home headline (default "Train here. Be styled here. See the work.").
2. The actual fixed start times.
3. Patch tests: walk-in windows or a bookable ten-minute slot.
4. Partner brands and permission to show logos.
5. Educator price tier: yes or no.
