"""Twoinlove's content for the Python side (wraps theme/assets/yb-kit.js + yb-data.js; JSON crosses the bridge).

    yb.meta()            areas, tool categories, counts
    yb.knots(area)       knot cards (id, name, line, area, area_name, urgent, icon); yb.knot(id) = the whole knot
    yb.tools(cat)        tool cards; yb.tool(id) = the whole tool; yb.tool_cards(ids) / yb.knot_cards(ids)
    yb.courses()         courses with their lessons; yb.lesson(id) = one lesson (+ course, next, prev, try_card)
    yb.checks(), yb.check(id), yb.decks(), yb.deck(id), yb.today() = the card of the day, yb.search(q)
    yb.partner()         the partner's name for scripts ("" if not set); yb.fill(text) puts it into {partner}
    yb.progress()        lessons done {id: score}: the account's for members, this browser's for guests
"""
import json

import anvil.server
from anvil.js import window

from . import state

_c: dict = {}


def _j(fn, *args):
    return json.loads(fn(*args))


def _eng():
    return window.YB.json


def meta():
    if "meta" not in _c:
        _c["meta"] = _j(_eng().meta)
    return _c["meta"]


def area_name(area_id):
    for a in meta()["areas"]:
        if a["id"] == area_id:
            return a["name"]
    return ""


def cat_name(cat_id):
    for c in meta()["cats"]:
        if c["id"] == cat_id:
            return c["name"]
    return ""


def knots(area=""):
    key = "knots:" + (area or "")
    if key not in _c:
        _c[key] = _j(_eng().knots, area or "")
    return _c[key]


def knot(ident):
    return _j(_eng().knot, str(ident or ""))


def tools(cat=""):
    key = "tools:" + (cat or "")
    if key not in _c:
        _c[key] = _j(_eng().tools, cat or "")
    return _c[key]


def tool(ident):
    return _j(_eng().tool, str(ident or ""))


def tool_cards(ids):
    return _j(_eng().tool_cards, json.dumps(list(ids or [])))


def knot_cards(ids):
    return _j(_eng().knot_cards, json.dumps(list(ids or [])))


def courses():
    if "courses" not in _c:
        _c["courses"] = _j(_eng().courses)
    return _c["courses"]


def all_lessons():
    return [le for co in courses() for le in co["lessons"]]


def lesson(ident):
    return _j(_eng().lesson, str(ident or ""))


def checks():
    if "checks" not in _c:
        _c["checks"] = _j(_eng().checks)
    return _c["checks"]


def check(ident):
    return _j(_eng().check, str(ident or ""))


def decks():
    if "decks" not in _c:
        _c["decks"] = _j(_eng().decks)
    return _c["decks"]


def deck(ident):
    return _j(_eng().deck, str(ident or ""))


def today():
    day = int(window.Date.now() / 86400000)
    return _j(_eng().today, day)


def search(q):
    return _j(_eng().search, q or "")


# ---------------------------------------------------------------- the partner's name in scripts
def partner():
    me = state.me()
    if me:
        return me.get("partner_name") or ""
    return state.store_get("partner", "") or ""


def set_partner(name):
    name = (name or "").strip()[:40]
    me = state.me()
    if me:
        r = state.call("set_partner_name", name)
        if r:
            me["partner_name"] = r["partner_name"]
            return True
        return False
    state.store_set("partner", name)
    return True


def fill(text):
    return (text or "").replace("{partner}", partner() or "love")


# ---------------------------------------------------------------- lesson progress
def local_progress():
    p = window.JSON.stringify(state.store_get("lessons", {}) or {})
    d = json.loads(str(p))
    return d if isinstance(d, dict) else {}


def progress():
    """{lesson_id: score} for members (from the server, cached for the visit) or guests (this browser)."""
    if state.me():
        if "progress" not in _c:
            r = anvil.server.call("progress_get")
            _c["progress"] = {k: v["score"] for k, v in r["lessons"].items()}
        return _c["progress"]
    return local_progress()


def mark_done(lesson_id, score):
    if state.me():
        r = state.call("lesson_done", lesson_id, int(score))
        if r:
            _c["progress"] = {k: v["score"] for k, v in r["lessons"].items()}
            return True
        return False
    p = local_progress()
    p[lesson_id] = max(int(score), int(p.get(lesson_id, 0)))
    state.store_set("lessons", p)
    return True


def merge_local_progress():
    """After signing in: lessons finished as a guest join the account (once)."""
    p = local_progress()
    if p and state.me():
        r = anvil.server.call("progress_merge", p)
        if isinstance(r, dict) and r.get("ok"):
            state.store_set("lessons", {})
            _c.pop("progress", None)


def forget_progress():
    _c.pop("progress", None)


def next_lesson():
    """The first lesson not done yet (or None when all are done)."""
    done = progress()
    for co in courses():
        for le in co["lessons"]:
            if le["id"] not in done:
                return dict(le, course=co["name"], course_id=co["id"])
    return None


# ---------------------------------------------------------------- the Baloney button's memory (this browser)
def baloney_mine():
    raw = state.store_get("baloney", []) or []
    return set(json.loads(str(window.JSON.stringify(raw))))


def baloney_add(key):
    mine = baloney_mine()
    mine.add(key)
    state.store_set("baloney", sorted(mine)[-400:])
