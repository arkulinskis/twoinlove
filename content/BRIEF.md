# Twoinlove content brief (read all of it before writing)

Twoinlove (twoinlove.yourupskill.com) is a free relationship helper for adults **25 and over**, in any kind of couple (woman + man,
man + man, woman + woman, and anyone else). One person uses it alone (their partner may or may not); it helps them
**identify problems** ("knots") and **find solutions** ("tools", lessons, conversation cards).

**Motto:** "There's no undo for the past. But there are boxes to put it away, and new ways to grow together."
The app's two big ideas: (1) the past can't be changed, but it can be *named, packed and put away* in a box with a lid
rule (not reopened as a weapon in every fight); (2) the future is grown together, on purpose, in small habits.

The look is pink and purple with hearts everywhere; the voice is warm, a bit playful, never preachy, never cheesy.
Every piece of advice has a **Baloney button** where readers say "this is baloney" and why, so write advice that is
specific and honest about its limits: it should survive that button.

## Voice and rules (the checker enforces the ones marked *)

- Plain words, second person ("you", "your partner"). Short sentences. Concrete examples.
- **Inclusive:** never assume genders. Say "your partner". When an example needs names, use varied fictional couples
  (Sam and Priya, Marco and Luis, Aisha and Jen, Tom and Grace, Noor and Eli, Dev and Kate, Ruth and Ama...). Never
  "the husband/wife" as a default, never "girls are like / men always".
- **Adults 25+**, long-term relationships, living together or not, married or not.
- *No em dashes or en dashes anywhere (the characters U+2014 and U+2013). Use commas, colons, full stops or "to".*
- *Straight apostrophes and quotes only inside JSON strings are fine; don't use curly quotes.*
- *No HTML, no markdown, no links inside text fields* (sources go in `source` as plain text).
- No buzzwords (unlock, empower, journey, elevate, seamless, game-changer, supercharge).
- **Facts must be real.** Name the researcher or source for every claim of research (Gottman, Sue Johnson / EFT,
  Stan Tatkin, Esther Perel, Emily Nagoski, Rosemary Basson, Arthur Aron, Harville Hendrix, Markman / PREP,
  Everett Worthington / REACH, Eve Rodsky / Fair Play, Amir Levine / attachment, Brené Brown, Terry Real, Shirley Glass,
  Lori Gottlieb, Esther Perel's "Mating in Captivity", Impett et al. 2024 on love languages...). Never invent a
  statistic, a study or a quote. If you are not sure of a number, leave the number out. Label popular ideas honestly
  ("a popular idea; the research is thin" for love languages, for example).
- Use web search to check facts you are not sure of (Gottman Institute articles, APA, peer-reviewed abstracts,
  NIH/PubMed). Reddit and Medium can't be read by the tools; don't cite them.
- Safety first: anything that sounds like control, threats, violence, sexual coercion, stalking or fear is **not a
  knot to fix together**. Say so and point to the Safety page (`"safety"` in tool/knot links isn't needed: the app
  adds the help lines). Couples therapy is not advised when there is abuse (standard guidance): say that where it fits.
- Don't diagnose the partner ("your partner is a narcissist"). Talk about patterns and your part.

## Areas (fixed ids)

| id | name |
|---|---|
| talk | Talking and listening |
| fights | Fights and repair |
| trust | Trust and honesty |
| close | Closeness and sex |
| money | Money |
| home | Home and the mental load |
| family | Family, friends and exes |
| change | Life changes |
| self | The part you bring |
| safety | Safety |

## Fixed ids (use exactly these when you link things)

**Knots** (area: ids):
- talk: never-listen, mind-reading, pursue-withdraw, feelings-locked, different-styles
- fights: same-fight, contempt, stonewalling, escalation, no-apology, keeping-score
- trust: affair, emotional-affair, small-lies, phone-secrecy, jealousy
- close: low-sex, desire-mismatch, roommates, touch-starved, feeling-unseen
- money: money-fights, spender-saver, money-secrets, earning-gap
- home: mental-load, chore-war, tidy-messy
- family: in-laws, friends-vs-partner, ex-shadow, blended-family
- change: new-baby, kids-took-over, long-distance, illness, job-stress, empty-nest, different-futures
- self: anxious-attachment, avoidant-partner, old-wounds, stress-spillover, losing-yourself
- safety: controlling, abuse

**Tools** (category: ids):
- talk: soft-startup, speaker-listener, i-statements, stress-talk, state-of-union, dreams-in-conflict, mirror-validate
- repair: time-out, repair-attempts, five-part-apology, after-the-fight, hold-me-tight, reach-forgiveness
- closeness: turn-toward, six-second-kiss, two-two-two, thirty-six, appreciation, intimacy-menu, sensate-focus, scheduled-intimacy
- everyday: money-date, fair-play, weekly-check-in, reunion-ritual, phone-free, family-boundaries
- past: the-box, lid-rule, unsent-letter, trigger-map, rebuild-trust
- solo: self-soothe, own-your-part, needs-inventory, values-compass

**Card decks:** love-maps, appreciation, dreams, repair, closeness, money, future, fun

## File formats (JSON, UTF-8, one file each, in this folder)

### knots.json: a list of objects
```json
{
  "id": "same-fight",                      // from the fixed list
  "area": "fights",
  "name": "The same fight on repeat",      // 2 to 6 words, plain
  "line": "One sentence: what it is, in the reader's words.",          // 8 to 30 words
  "signs": ["5 to 7 short things it looks like, 'You...' or 'One of you...'"],   // each 4 to 22 words
  "under": "What's really going on underneath, with the research. 90 to 170 words.",
  "myth": ["The common belief (one sentence).", "What's actually true (one or two sentences)."],
  "steps": ["4 to 6 concrete things that help, each 10 to 40 words, starting with a verb."],
  "box": "One sentence: what from the past to pack into a box for this knot (or what NOT to box).",
  "grow": "One sentence: the new way to grow together.",
  "tools": ["2 to 4 tool ids"],
  "pro": "When to see a couples therapist or other help, 20 to 60 words. Safety knots: why couples therapy isn't the first step.",
  "source": "Plain-text sources, e.g. 'Gottman and Silver, The Seven Principles for Making Marriage Work (1999); Gottman Institute, \"The Four Horsemen\"'.",
  "tags": ["3 to 10 search words people type: 'nag', 'ignored', 'silent treatment'"],
  "urgent": false                          // true only for the safety knots
}
```

### tools.json: a list of objects
```json
{
  "id": "soft-startup",
  "cat": "talk",
  "name": "Soft start-up",                 // 2 to 5 words
  "line": "One sentence: what it does.",   // 8 to 28 words
  "time": "5 minutes",                     // short
  "who": "together",                       // together | solo | either
  "why": "Why it works, with the research and its limits. 60 to 130 words.",
  "steps": ["4 to 8 steps, each 8 to 40 words, starting with a verb."],
  "script": ["Optional: 0 to 5 fill-in lines the reader can say, using {partner} for the partner's name, e.g. '{partner}, I feel ... about ... and I need ...'"],
  "watch": "One sentence: the common mistake to avoid.",
  "source": "Plain-text sources.",
  "widget": "",                            // optional, ONLY one of: "timer:<minutes>", "deck:<deck id>", "breath", "box"
  "tags": ["3 to 10 search words"]
}
```
Widgets to use: time-out -> "timer:20"; six-second-kiss -> "" ; self-soothe -> "breath"; the-box -> "box";
thirty-six -> "deck:love-maps"; appreciation -> "deck:appreciation"; dreams-in-conflict -> "deck:dreams";
after-the-fight -> "deck:repair"; money-date -> "deck:money"; stress-talk -> "timer:20"; state-of-union -> "timer:60".
Everything else "".

### decks.json: a list of 8 objects
```json
{ "id": "love-maps", "name": "Love maps", "line": "One sentence: when to use this deck.", "cards": ["20 open questions, each 6 to 26 words, ending with '?'"] }
```
Closeness deck: warm and adult but not explicit. Repair deck: questions for after a fight has cooled down.

### courses.json: a list of 6 courses, 4 lessons each
```json
{
  "id": "how-love-works", "name": "How love works", "line": "One sentence.",
  "lessons": [
    {
      "id": "bids",                          // unique across all courses
      "name": "Bids: the small moments that decide everything",
      "mins": 4,
      "read": ["3 to 5 paragraphs, each 40 to 110 words. Use one fictional couple example."],
      "key": "The one-line takeaway (8 to 25 words).",
      "quiz": [
        { "q": "Question?", "options": ["3 or 4 options"], "answer": 0, "why": "One or two sentences explaining." }
      ],                                     // exactly 3 questions; vary which option is right
      "try": "turn-toward",                  // one tool id
      "source": "Plain-text sources."
    }
  ]
}
```
Courses (ids fixed, lessons up to you within the theme):
1. `how-love-works` How love works: bids and turning toward; the 5 to 1 ratio in conflict; love maps; attachment and why we protest.
2. `fighting-fair` Fighting fair: the four horsemen and their antidotes; soft start-up; flooding and time-outs; repair attempts.
3. `boxes` The past goes in boxes: why there's no undo; rumination vs processing; forgiveness is not forgetting or excusing; the box ritual and lid rules.
4. `trust` Trust: how trust is built in small moments; small lies; after a betrayal (atone, attune, attach); jealousy.
5. `desire` Closeness and desire: spontaneous vs responsive desire; novelty and doing new things together; touch; talking about sex.
6. `grow-together` Growing together: perpetual vs solvable problems; dreams within conflict; rituals of connection; fairness at home and with money.

### checks.json: a list of 7 check-ups
```json
{
  "id": "checkup",
  "name": "The relationship check-up",
  "line": "One sentence.",
  "time": "6 minutes",
  "intro": "Two or three sentences: what it does, that it isn't a validated test (say 'our own check, not a validated test' unless it is one).",
  "kind": "dims",                           // dims | quadrant | flags
  "scale": ["Not at all", "A little", "Somewhat", "Mostly", "Very much"],   // labels, scored 0..n-1
  "items": [ { "q": "Statement in first person, 6 to 24 words.", "dim": "talk", "rev": false } ],
  "dims": { "talk": { "name": "Talking and listening", "low": "What a LOW score means (one or two sentences).", "high": "What a HIGH score means.", "knots": ["knot ids"], "tools": ["tool ids"] } }
}
```
Scoring (the app does it): each item's value 0..n-1 (reversed when `rev`), each dim = average as 0 to 100.
**Higher always means healthier**, except in kind "quadrant" and "flags" (below). Phrase items so agreeing is healthy,
or set `rev: true` when agreeing is the problem.
- `checkup` (kind dims): 30 items, 3 per area for the first nine areas (no safety items), dims keyed by area id.
- `horsemen` The four horsemen check (kind dims): 16 items, 4 per dim: criticism, contempt, defensiveness, stonewalling.
  Here items describe the horseman ("I bring up problems as what's wrong with my partner"), so set `rev: true` on each
  item that describes the horseman (high score = less of it = healthier). Name dims "Criticism" etc.
- `attachment` Your attachment style (kind quadrant): 12 items, 6 dim "anxiety", 6 dim "avoidance", not reversed:
  high = more anxiety / more avoidance. Add `"quadrants": {"secure": {...}, "anxious": {...}, "avoidant": {...}, "fearful": {...}}`
  each `{ "name", "text" (two or three sentences), "knots": [...], "tools": [...] }`. Say clearly it's our own short
  version inspired by the ECR-R research (Fraley, Waller, Brennan 2000), not the ECR-R itself.
- `conflict` Pursue or withdraw? (kind dims): 12 items, dims "pursue" and "withdraw" (high = more of it; set no rev,
  and in dims say high = more of the move). The app shows these two as bars without calling one healthier. Add
  `"note": "..."` explaining the pursue-withdraw dance (Sue Johnson).
- `feel-loved` How you feel loved (kind dims): 15 items, 3 each: words, time, help, gifts, touch (high = matters more
  to you). Add a `"note"` saying the five love languages are a popular idea (Chapman 1992) and the research doesn't
  back fixed "languages" (Impett, Park, Muise 2024), so use it as a conversation starter.
- `ready-box` Ready to put it in a box? (kind dims): 10 items, dims "named", "felt", "repaired", "ready" (high = more
  ready). Ties to the motto.
- `safety` Is it a knot or a red flag? (kind flags): 14 yes/no items (`scale: ["No", "Yes"]`), each with
  `"flag": true` when a yes means danger (threats, hitting, forced sex, checking your phone, controlling money,
  cutting you off from friends, fear). Add `"intro"` saying everything stays in your browser and nothing is sent.

## Before you finish

Run `python -I tools/build_content.py --check <file>` in `C:\Users\arkvi\Documents\CLAUDE\twoinlove` until it prints
`OK`. Fix every error it lists. Don't edit other files in the app. Report: what you wrote, sources you leaned on,
anything you couldn't verify.
