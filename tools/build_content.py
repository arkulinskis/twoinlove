"""Check Twoinlove's content (content/*.json, see content/BRIEF.md) and build theme/assets/yb-data.js.

    python -I tools/build_content.py              check every file, then write theme/assets/yb-data.js
    python -I tools/build_content.py --check F    check one file only (knots.json, tools.json, ...); writes nothing

Prints OK or the list of problems (exit code 1). Run python tools/assets.py after a build (the ?v= hash).
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "content")
OUT = os.path.join(ROOT, "theme", "assets", "yb-data.js")

AREAS = {
    "talk": "Talking and listening", "fights": "Fights and repair", "trust": "Trust and honesty",
    "close": "Closeness and sex", "money": "Money", "home": "Home and the mental load",
    "family": "Family, friends and exes", "change": "Life changes", "self": "The part you bring", "safety": "Safety",
}
KNOTS = {
    "talk": "never-listen mind-reading pursue-withdraw feelings-locked different-styles",
    "fights": "same-fight contempt stonewalling escalation no-apology keeping-score",
    "trust": "affair emotional-affair small-lies phone-secrecy jealousy",
    "close": "low-sex desire-mismatch roommates touch-starved feeling-unseen",
    "money": "money-fights spender-saver money-secrets earning-gap",
    "home": "mental-load chore-war tidy-messy",
    "family": "in-laws friends-vs-partner ex-shadow blended-family",
    "change": "new-baby kids-took-over long-distance illness job-stress empty-nest different-futures",
    "self": "anxious-attachment avoidant-partner old-wounds stress-spillover losing-yourself",
    "safety": "controlling abuse",
}
TOOLS = {
    "talk": "soft-startup speaker-listener i-statements stress-talk state-of-union dreams-in-conflict mirror-validate",
    "repair": "time-out repair-attempts five-part-apology after-the-fight hold-me-tight reach-forgiveness",
    "closeness": "turn-toward six-second-kiss two-two-two thirty-six appreciation intimacy-menu sensate-focus scheduled-intimacy",
    "everyday": "money-date fair-play weekly-check-in reunion-ritual phone-free family-boundaries",
    "past": "the-box lid-rule unsent-letter trigger-map rebuild-trust",
    "solo": "self-soothe own-your-part needs-inventory values-compass",
}
DECKS = "love-maps appreciation dreams repair closeness money future fun".split()
COURSES = "how-love-works fighting-fair boxes trust desire grow-together".split()
CHECKS = "checkup horsemen attachment conflict feel-loved ready-box safety".split()

KNOT_AREA = {k: a for a, ks in KNOTS.items() for k in ks.split()}
TOOL_CAT = {t: c for c, ts in TOOLS.items() for t in ts.split()}
BANNED = ["unlock", "empower", "journey", "elevate", "seamless", "game-changer", "game changer", "supercharge"]


class Checker:
    def __init__(self, name):
        self.name = name
        self.errors = []

    def err(self, where, msg):
        self.errors.append("%s %s: %s" % (self.name, where, msg))

    def text(self, where, s, lo=None, hi=None, words=True, unit="words"):
        if not isinstance(s, str) or not s.strip():
            self.err(where, "missing text")
            return
        if "—" in s or "–" in s:
            self.err(where, "has an em/en dash")
        if any(c in s for c in "“”‘’"):
            self.err(where, "has curly quotes (use straight ones)")
        if re.search(r"<[a-z/][^>]*>|\]\(|https?://|\*\*", s):
            self.err(where, "has HTML, markdown or a link")
        low = s.lower()
        for b in BANNED:
            if re.search(r"\b" + re.escape(b) + r"\b", low):
                self.err(where, "buzzword '%s'" % b)
        n = len(s.split()) if words else len(s)
        if lo is not None and n < lo:
            self.err(where, "too short (%d %s, min %d)" % (n, unit, lo))
        if hi is not None and n > hi:
            self.err(where, "too long (%d %s, max %d)" % (n, unit, hi))

    def lst(self, where, xs, lo, hi):
        if not isinstance(xs, list):
            self.err(where, "must be a list")
            return []
        if not lo <= len(xs) <= hi:
            self.err(where, "needs %d to %d entries (has %d)" % (lo, hi, len(xs)))
        return xs

    def gender_check(self, where, s):
        if isinstance(s, str) and re.search(r"\b(your|the) (husband|wife|boyfriend|girlfriend)\b", s.lower()):
            self.err(where, "assumes a gender ('your husband/wife...'): say 'your partner'")


def check_knots(data, c):
    seen = set()
    for i, k in enumerate(c.lst("", data, 40, 60)):
        w = "#%d %s" % (i, k.get("id"))
        kid = k.get("id")
        if kid not in KNOT_AREA:
            c.err(w, "id not in the fixed knot list")
        elif KNOT_AREA[kid] != k.get("area"):
            c.err(w, "area should be %s" % KNOT_AREA[kid])
        if kid in seen:
            c.err(w, "duplicate id")
        seen.add(kid)
        c.text(w + " name", k.get("name"), 2, 7)
        c.text(w + " line", k.get("line"), 8, 32)
        for j, s in enumerate(c.lst(w + " signs", k.get("signs"), 5, 7)):
            c.text(w + " signs[%d]" % j, s, 4, 24)
            c.gender_check(w, s)
        c.text(w + " under", k.get("under"), 85, 180)
        m = c.lst(w + " myth", k.get("myth"), 2, 2)
        for j, s in enumerate(m):
            c.text(w + " myth[%d]" % j, s, 5, 50)
        for j, s in enumerate(c.lst(w + " steps", k.get("steps"), 4, 6)):
            c.text(w + " steps[%d]" % j, s, 8, 45)
            c.gender_check(w, s)
        c.text(w + " box", k.get("box"), 6, 40)
        c.text(w + " grow", k.get("grow"), 6, 40)
        for t in c.lst(w + " tools", k.get("tools"), 2, 4):
            if t not in TOOL_CAT:
                c.err(w, "unknown tool id '%s'" % t)
        c.text(w + " pro", k.get("pro"), 18, 70)
        c.text(w + " source", k.get("source"), 3, 90)
        c.lst(w + " tags", k.get("tags"), 3, 12)
        if bool(k.get("urgent")) != (k.get("area") == "safety"):
            c.err(w, "urgent must be true exactly for safety knots")
        for f in ("under", "line"):
            c.gender_check(w + " " + f, k.get(f))
    missing = set(KNOT_AREA) - seen
    if missing:
        c.err("", "missing knots: " + ", ".join(sorted(missing)))


def check_tools(data, c):
    seen = set()
    for i, t in enumerate(c.lst("", data, 30, 45)):
        w = "#%d %s" % (i, t.get("id"))
        tid = t.get("id")
        if tid not in TOOL_CAT:
            c.err(w, "id not in the fixed tool list")
        elif TOOL_CAT[tid] != t.get("cat"):
            c.err(w, "cat should be %s" % TOOL_CAT[tid])
        if tid in seen:
            c.err(w, "duplicate id")
        seen.add(tid)
        c.text(w + " name", t.get("name"), 1, 6)
        c.text(w + " line", t.get("line"), 8, 30)
        c.text(w + " time", t.get("time"), 1, 5)
        if t.get("who") not in ("together", "solo", "either"):
            c.err(w, "who must be together | solo | either")
        c.text(w + " why", t.get("why"), 55, 140)
        for j, s in enumerate(c.lst(w + " steps", t.get("steps"), 4, 8)):
            c.text(w + " steps[%d]" % j, s, 6, 45)
            c.gender_check(w, s)
        for j, s in enumerate(c.lst(w + " script", t.get("script", []), 0, 5)):
            c.text(w + " script[%d]" % j, s, 3, 40)
        c.text(w + " watch", t.get("watch"), 6, 40)
        c.text(w + " source", t.get("source"), 3, 90)
        wd = t.get("widget", "")
        if wd and not re.fullmatch(r"timer:\d{1,3}|breath|box|deck:(%s)" % "|".join(DECKS), wd):
            c.err(w, "bad widget '%s'" % wd)
        c.lst(w + " tags", t.get("tags"), 3, 12)
    missing = set(TOOL_CAT) - seen
    if missing:
        c.err("", "missing tools: " + ", ".join(sorted(missing)))


def check_decks(data, c):
    ids = []
    for i, d in enumerate(c.lst("", data, 8, 8)):
        w = "#%d %s" % (i, d.get("id"))
        ids.append(d.get("id"))
        c.text(w + " name", d.get("name"), 1, 5)
        c.text(w + " line", d.get("line"), 6, 30)
        cards = c.lst(w + " cards", d.get("cards"), 18, 24)
        for j, s in enumerate(cards):
            c.text(w + " cards[%d]" % j, s, 5, 28)
            if isinstance(s, str) and not s.strip().endswith("?"):
                c.err(w + " cards[%d]" % j, "should end with '?'")
        if len(set(cards)) != len(cards):
            c.err(w, "duplicate cards")
    if sorted(ids) != sorted(DECKS):
        c.err("", "deck ids must be exactly: " + ", ".join(DECKS))


def check_courses(data, c):
    ids, lids = [], set()
    for i, co in enumerate(c.lst("", data, 6, 6)):
        w = "#%d %s" % (i, co.get("id"))
        ids.append(co.get("id"))
        c.text(w + " name", co.get("name"), 1, 6)
        c.text(w + " line", co.get("line"), 6, 30)
        for j, le in enumerate(c.lst(w + " lessons", co.get("lessons"), 4, 5)):
            lw = "%s/%s" % (w, le.get("id"))
            if not le.get("id") or le.get("id") in lids:
                c.err(lw, "missing or duplicate lesson id")
            lids.add(le.get("id"))
            c.text(lw + " name", le.get("name"), 2, 12)
            if not isinstance(le.get("mins"), int) or not 2 <= le["mins"] <= 9:
                c.err(lw, "mins must be a whole number 2 to 9")
            for k, p in enumerate(c.lst(lw + " read", le.get("read"), 3, 5)):
                c.text(lw + " read[%d]" % k, p, 35, 120)
                c.gender_check(lw, p)
            c.text(lw + " key", le.get("key"), 7, 28)
            answers = []
            for k, q in enumerate(c.lst(lw + " quiz", le.get("quiz"), 3, 3)):
                qw = lw + " quiz[%d]" % k
                c.text(qw + " q", q.get("q"), 4, 35)
                opts = c.lst(qw + " options", q.get("options"), 3, 4)
                for o in opts:
                    c.text(qw + " option", o, 1, 25)
                a = q.get("answer")
                if not isinstance(a, int) or not 0 <= a < len(opts):
                    c.err(qw, "answer must be an index into options")
                answers.append(a)
                c.text(qw + " why", q.get("why"), 6, 50)
            if len(answers) == 3 and len(set(answers)) == 1 and answers[0] == 0:
                c.err(lw, "every right answer is the first option: vary them")
            if le.get("try") not in TOOL_CAT:
                c.err(lw, "try must be a tool id")
            c.text(lw + " source", le.get("source"), 3, 90)
    if sorted(ids) != sorted(COURSES):
        c.err("", "course ids must be exactly: " + ", ".join(COURSES))


def check_checks(data, c):
    ids = []
    for i, ch in enumerate(c.lst("", data, 7, 7)):
        cid = ch.get("id")
        w = "#%d %s" % (i, cid)
        ids.append(cid)
        c.text(w + " name", ch.get("name"), 2, 8)
        c.text(w + " line", ch.get("line"), 6, 30)
        c.text(w + " time", ch.get("time"), 1, 4)
        c.text(w + " intro", ch.get("intro"), 15, 90)
        kind = ch.get("kind")
        if kind not in ("dims", "quadrant", "flags"):
            c.err(w, "kind must be dims | quadrant | flags")
        scale = c.lst(w + " scale", ch.get("scale"), 2, 5)
        dims = ch.get("dims") or {}
        if kind != "flags" and not isinstance(dims, dict) or (kind != "flags" and not dims):
            c.err(w, "dims missing")
        items = c.lst(w + " items", ch.get("items"), 10, 30)
        for j, it in enumerate(items):
            c.text(w + " items[%d]" % j, it.get("q"), 4, 28)
            if kind != "flags" and it.get("dim") not in dims:
                c.err(w + " items[%d]" % j, "dim '%s' not in dims" % it.get("dim"))
        for d, v in (dims.items() if isinstance(dims, dict) else []):
            c.text(w + " dims." + d + " name", v.get("name"), 1, 6)
            c.text(w + " dims." + d + " low", v.get("low"), 6, 50)
            c.text(w + " dims." + d + " high", v.get("high"), 6, 50)
            for k in v.get("knots") or []:
                if k not in KNOT_AREA:
                    c.err(w + " dims." + d, "unknown knot '%s'" % k)
            for t in v.get("tools") or []:
                if t not in TOOL_CAT:
                    c.err(w + " dims." + d, "unknown tool '%s'" % t)
        if kind == "quadrant":
            qs = ch.get("quadrants") or {}
            if sorted(qs) != ["anxious", "avoidant", "fearful", "secure"]:
                c.err(w, "quadrants must be secure, anxious, avoidant, fearful")
            for qn, v in qs.items():
                c.text(w + " " + qn, v.get("text"), 15, 80)
                for k in v.get("knots") or []:
                    if k not in KNOT_AREA:
                        c.err(w + " " + qn, "unknown knot '%s'" % k)
                for t in v.get("tools") or []:
                    if t not in TOOL_CAT:
                        c.err(w + " " + qn, "unknown tool '%s'" % t)
        if kind == "flags":
            if scale != ["No", "Yes"]:
                c.err(w, "flags checks use scale ['No', 'Yes']")
            if not any(it.get("flag") for it in items):
                c.err(w, "no item has flag: true")
        if ch.get("note") is not None:
            c.text(w + " note", ch.get("note"), 10, 90)
    if sorted(ids) != sorted(CHECKS):
        c.err("", "check ids must be exactly: " + ", ".join(CHECKS))
    by = {ch.get("id"): ch for ch in data if isinstance(ch, dict)}
    cu = by.get("checkup")
    if cu and sorted((cu.get("dims") or {}).keys()) != sorted(a for a in AREAS if a != "safety"):
        c.err("checkup", "dims must be the nine area ids (no safety)")


FILES = {
    "knots.json": ("KNOTS", check_knots), "tools.json": ("TOOLS", check_tools), "decks.json": ("DECKS", check_decks),
    "courses.json": ("COURSES", check_courses), "checks.json": ("CHECKS", check_checks),
}


def load(name):
    with open(os.path.join(CONTENT, name), encoding="utf-8") as f:
        return json.load(f)


def check(name):
    c = Checker(name)
    try:
        data = load(name)
    except FileNotFoundError:
        return ["%s: missing" % name], None
    except json.JSONDecodeError as e:
        return ["%s: not valid JSON: %s" % (name, e)], None
    FILES[name][1](data, c)
    return c.errors, data


def main(argv):
    if len(argv) >= 2 and argv[0] == "--check":
        name = os.path.basename(argv[1])
        if name not in FILES:
            print("unknown file; one of: " + ", ".join(FILES))
            return 1
        errors, _ = check(name)
        print("\n".join(errors[:200]) if errors else "OK")
        if len(errors) > 200:
            print("... and %d more" % (len(errors) - 200))
        return 1 if errors else 0
    allerr, out = [], {}
    for name, (var, _) in FILES.items():
        errors, data = check(name)
        allerr += errors
        out[var] = data
    if allerr:
        print("\n".join(allerr[:200]))
        return 1
    out["AREAS"] = [{"id": a, "name": n} for a, n in AREAS.items()]
    out["TOOL_CATS"] = list(TOOLS.keys())
    body = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    js = ("/* yb-data.js: Twoinlove's content, built by tools/build_content.py from content/*.json. Don't edit by hand. */\n"
          "window.YB_DATA = " + body.replace("</", "<\\/") + ";\n")
    with open(OUT, "wb") as f:
        f.write(js.encode("utf-8"))
    print("OK: wrote %s (%d KB)" % (os.path.relpath(OUT, ROOT), len(js) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
