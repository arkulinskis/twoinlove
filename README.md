# Twoinlove

A relationship helper for adults 25 and over, in any kind of couple (man and woman, two men, two women; married or
not). It helps one person name what's knotted between them and their partner, put old hurts away for good, and grow
together with small habits that research backs. The motto: *there's no undo for the past, but there are boxes to put
it away, and new ways to grow together.* Every piece of advice has a **Baloney?** button for honest pushback.
Built on [Anvil](https://anvil.works) as native Anvil Forms (Python + HTML templates, a layout, custom components,
RepeatingPanels).

- **App repo:** github.com/arkulinskis/twoinlove (branch `master`). Anvil pulls `master`.
- **Live:** https://twoinlove.yourupskill.com (planned; not published yet)

## What it does

**Untangle (#knots, #knot/<id>)**: 46 common relationship knots in 10 areas (talking and listening, fights and repair,
trust and honesty, closeness and sex, money, home and the mental load, family, friends and exes, life changes, the
part you bring, safety). Each knot: what it looks like,
what's really under it, a myth and the truth, what helps (steps), what goes in the box and how you grow, tools to try,
related lessons, when to see a pro, sources. The safety knots (controlling behaviour, abuse) carry a red notice that points to Safety.
Search box with plain words ("we keep fighting about money"), area chips.

**Check-ups (#checks, #check/<id>)**: 7 self-checks scored in the browser: the relationship check-up (30 items, 9
topics), the four horsemen, attachment style (anxious / avoidant), pursue or withdraw, how you feel loved, ready to
box it, and "Is this safe for you?" (12 warning signs, no score: never saved, sent or put in the address; it leads to help lines). Bars per topic, matching knots and
tools. Members' results are saved and compared with "last time".

**Learn (#learn, #lesson/<id>)**: 6 courses x 4 lessons (how love works, fighting fair, the past goes in boxes,
trust, closeness and desire, growing together). Each lesson: a short read, the key idea, 3 quiz questions with explanations, a tool to
try, previous / next. Progress for guests stays in the browser and joins the account at sign-in.

**Grow tools (#tools, #tool/<id>)**: 36 tools in 6 groups (talk, repair, closeness, everyday, the past, on your own), with steps, scripts that use your partner's name, what to
watch for, why it works. Some have widgets: a countdown timer with a ring (time-out, stress-reducing talk, state of
the union), a breathing heart (in 4, out 6), a link to a card deck or the Box Room. "Add to my grow plan" for members.

**Talk cards (#cards, #cards/<deck>)**: 8 decks x 20 questions (love maps, appreciation, dreams within
conflict, after a fight, closeness, money talks, our future, just for fun); back / next / shuffle; partner's name filled in.

**The Box Room (#boxes)**: pack an old hurt into a box (label, what happened, what to keep from it, a lid rule,
a colour), seal it, open it only on purpose (counted), or let it go for good. Private to the member. "Show me an
example box" for a first visit. Guests see the ritual explained with three drawn boxes.

**Grow plan (#plan)**: the tools a member practises; tick each week (8 weeks of hearts per tool, streaks); a vine
that grows a leaf for every tick (up to 11).

**Home (#home)**: hello + motto, the partner's-name prompt, today's small thing (a card of the day), next lesson with
a progress bar, boxes, this week's plan with the vine, latest check-ups, links.

**For the two of you (since New Dawn, December 2026)**: two accounts can be linked with a one-time code that both sides
accept (#shared). Everything stays private unless a line is shared one by one, with a confirmation. #shared lists
everything the partner can read right now; "Take back" and "End the link now" work at once.
- **Answer apart, open together (#apart)**: one question, two sealed answers. The server gives nothing away, not even
  that an answer is in, until both are there.
- **Our good list (#good)**, **Ten-minute evening (#evening)** (days you choose, calendar file, no reminders).
- **Pause (#pause)**: a break with a proposed time to come back; it stays on the device. **Repair drafts (#draft)**:
  fixed rules in the browser, no AI, nothing sent. Both work signed out.
- **Printable cards (#deck)**: four free cards, 40 for buyers, A4 and US Letter. **Finding a therapist (#therapist)**:
  questions, costs and official registers, with sources and dates.
- **Admin**: Reviews (who reviewed which tool, shown only when complete; printable review pack), Paid texts (import).

**Price**: everything above is free except the extras: the 40 cards alone $9 (no account needed), or $19 once for both
partners (cards, the same cards in Answer apart, eight longer evenings). No subscription. Nothing is sold until the App
Secret `stripe_secret_key` is set and the private text file is imported in Admin -> Paid texts.

**The Baloney button** (every knot, tool, lesson, card, check-up, the Box Room ritual, today's card): pick why
(doesn't fit us, too simple, wrong, assumes too much, could make things worse, something else) and add a comment.
Works signed out (12 an hour per browser). Public count of real comments under the button. Admins read them in
Admin -> Baloney (new / heard / fixed, a note, the most-called advice).

**Safety (#safety)**: when it's more than a knot (fear, control, threats, force): what that looks like, help lines
by country (US, Canada, Québec, UK, Australia, France, Latvia, findahelpline.com) and a **Quick exit** button (jumps to
a weather search). Linked in the footer of every page.

**Accounts**: email + password or Continue with Google, Profile (name, partner's name, theme, reset password,
**Delete my account and everything in it**), Privacy & Terms (25+), Submit feedback (Prepsto).

**Admin**: overview (members, new baloney, boxes, feedback), Baloney, feedback, users, demo data (3 demo people with
baloney comments, boxes and plans; never shown to members).

**Content** lives in `content/*.json` (knots, tools, decks, courses, checks; `content/BRIEF.md` = the voice rules)
and is built into `theme/assets/yb-data.js` by `python tools/build_content.py` (checks every file first).

## Setting it up in Anvil (once)

1. Anvil editor: **Create app → Clone from GitHub**, paste `https://github.com/arkulinskis/twoinlove`.
2. Check the **Users** service (email + password, Continue with Google, sign-up on).
3. Accept the **Schema Mismatch** alert with **"The schema of the source code is correct"**.
4. **App Secrets**: create `admin_emails` = your email (never written in the code). Run it, sign in with **Continue with
   Google** using that email (it becomes the admin), then **Publish**.
5. Admin status report (users, rows, errors): `/_/api/admin/status` while signed in as an admin.

<!-- libraries:start -->
## Libraries and outside services

What this project uses besides its own code. Generated by `APP_MAKER/tools/libraries.py`; to change it, edit `APP_MAKER/libraries/catalog.py` and re-run the script.

| Name | How it gets in | Used here for |
|---|---|---|
| [Stripe Payment Links](https://stripe.com/payments/payment-links) | Outside web service | A ready-made Stripe checkout page for one product or price, shared as a link. |
| [Google Fonts](https://fonts.google.com) | Loaded from a CDN | Figtree, Playfair Display |

**Built into the browser:** localStorage.

**Anvil platform:** Anvil, Anvil Data Tables, Anvil Email, Anvil JS bridge (anvil.js), Anvil Secrets, Anvil Users, Anvil Google service, Anvil HTTP, Anvil timezones (anvil.tz).

**Build and test tools (not shipped):** axe-core, Node.js, Headless Chrome (DevTools Protocol), PyYAML.

<!-- libraries:end -->

## Working on it

See `.claude/skills/twoinlove/SKILL.md`. In short:

```
python tools/build_content.py            # after editing content/*.json -> theme/assets/yb-data.js
python tools/check.py                    # Anvil's validator, JS syntax, asset hashes, server tests -> ALL CHECKS PASSED
python -I tools/ui_test.py               # the real app in the Anvil App Server (Docker) driven by headless Chrome
python -I tools/ui_test.py --shots DIR   # + screenshots of every page (desktop/phone, light/dark, guest/member)
node tools/testing/test_tw.js             # the drafting rules, calendar file and card sheets
node tools/live/two.mjs http://localhost:PORT OUTDIR [pack.json]   # a guest and two partners in the running app
git push origin master                   # deploy
```

## Project layout

```
client_code/    startup.py, router.py, state.py, auth.py, legal.py, yb.py (content + progress helpers)
                Layouts/Shell; Pages/ Landing Home Knots Knot Tools Tool Learn Lesson Checks Check Cards Boxes Plan
                Safety SafeCheck Pause Draft Good Apart Evening Shared Deck Therapist Profile Auth Admin; Components/ Baloney Timer Breath Vine Cords ShareChoice; Items/ Card Chip Li Step
                Para QuizQ CheckQ Bar LessonRow CourseBlock BoxCard PlanRow BaloneyRow HelpLine ...;
                Dialogs/ BaloneyDialog BoxDialog BoxOpen
server_code/    common.py, Accounts, Admin, Baloney, BoxRoom, Growth, Couple, Apart, Evening, Extras, Reviews, DemoData, Feedback, SchemaCheck, legal_server
content/        knots.json tools.json decks.json courses.json checks.json BRIEF.md
theme/assets/   app.css (tokens + kit), yb.css (Twoinlove's pages), yb-data.js (built content), yb-kit.js (content
                bridge, timer, quick exit), tw.css + tw-kit.js + tw-nd.js (couple pages, prints, the 3D cords), app-kit.js, icons.css (generated), theme.css (spinner), icon.svg + PNGs
tools/          build_content.py, forms_parts.py + forms_pages.py (generators used once to scaffold the forms),
                check.py, assets.py, ui_test.py + ui/, testing/
```
