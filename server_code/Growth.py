"""A member's own things: the partner's name used in scripts, the grow plan (tools with weekly ticks),
lesson progress and saved check-up results, plus Home's summary in one call. All private to the member.

The content itself (lessons, tools, checks) lives in the browser (theme/assets/yb-data.js), so ids are checked for
shape here, not against the content.
"""
import datetime as dt
import re

import anvil.server
import anvil.users
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Couple, DemoData, Evening

ID = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")
MAX_PLAN = 12


def week_key(d=None):
    d = d or C.now().date()
    y, w, _ = d.isocalendar()
    return "%d-W%02d" % (y, w)


def last_weeks(n=8):
    today = C.now().date()
    return [week_key(today - dt.timedelta(weeks=i)) for i in range(n - 1, -1, -1)]


def streak(ticks):
    """Weeks in a row with a tick, counting back from this week (or last week, if this week isn't ticked yet)."""
    s = set(ticks or [])
    today = C.now().date()
    start = 0 if week_key(today) in s else 1
    n = 0
    while week_key(today - dt.timedelta(weeks=start + n)) in s:
        n += 1
    return n


def plan_dict(r):
    ticks = list(r["ticks"] or [])
    weeks = last_weeks()
    return {"id": r.get_id(), "tool": r["tool"], "note": r["note"] or "", "added": C.iso(r["added"]),
            "this_week": week_key() in ticks, "streak": streak(ticks), "total": len(ticks),
            "weeks": [{"week": w, "on": w in ticks} for w in weeks]}


# ---------------------------------------------------------------- partner's name (used in scripts)
@anvil.server.callable(require_user=True)
def set_partner_name(name):
    me = C.require_user()
    name = C.text(name, 40)
    me["partner_name"] = name
    return C.ok(partner_name=name)


# ---------------------------------------------------------------- grow plan
@anvil.server.callable(require_user=True)
def plan_list():
    me = C.require_user()
    rows = app_tables.plan_items.search(tables.order_by("added"), owner=me)
    return {"items": [plan_dict(r) for r in rows], "week": week_key()}


@anvil.server.callable(require_user=True)
def plan_add(tool_id, note=""):
    me = C.require_user()
    if not isinstance(tool_id, str) or not ID.match(tool_id):
        return C.fail("Unknown tool.")
    if app_tables.plan_items.get(owner=me, tool=tool_id) is not None:
        return C.fail("It's already in your grow plan.")
    if len(app_tables.plan_items.search(owner=me)) >= MAX_PLAN:
        return C.fail("Your plan has %d things already. Fewer, done often, grows more." % MAX_PLAN)
    r = app_tables.plan_items.add_row(owner=me, tool=tool_id, note=C.text(note, 200), added=C.now(), ticks=[],
                                      is_demo=False)
    return C.ok(item=plan_dict(r))


@anvil.server.callable(require_user=True)
def plan_remove(item_id):
    me = C.require_user()
    r = C.row_by_id(app_tables.plan_items, item_id)
    if r is None or r["owner"] != me:
        return C.fail("That isn't in your plan.")
    r.delete()
    return C.ok()


@anvil.server.callable(require_user=True)
def plan_tick(item_id, on=True):
    """Tick (or untick) this week for one plan item."""
    me = C.require_user()
    r = C.row_by_id(app_tables.plan_items, item_id)
    if r is None or r["owner"] != me:
        return C.fail("That isn't in your plan.")
    ticks = [t for t in (r["ticks"] or []) if t != week_key()]
    if on:
        ticks.append(week_key())
    r["ticks"] = sorted(ticks)[-104:]
    return C.ok(item=plan_dict(r))


# ---------------------------------------------------------------- lessons
def _progress(me):
    return {r["lesson"]: {"done": C.iso(r["done"]), "score": int(r["score"] or 0)}
            for r in app_tables.progress.search(owner=me)}


@anvil.server.callable(require_user=True)
def progress_get():
    return {"lessons": _progress(C.require_user())}


@anvil.server.callable(require_user=True)
def lesson_done(lesson_id, score):
    me = C.require_user()
    if not isinstance(lesson_id, str) or not ID.match(lesson_id):
        return C.fail("Unknown lesson.")
    if not isinstance(score, int) or isinstance(score, bool) or not 0 <= score <= 5:
        return C.fail("That score doesn't look right.")
    r = app_tables.progress.get(owner=me, lesson=lesson_id)
    if r is None:
        app_tables.progress.add_row(owner=me, lesson=lesson_id, done=C.now(), score=score, is_demo=False)
    elif score >= int(r["score"] or 0):
        r.update(done=C.now(), score=score)
    return C.ok(lessons=_progress(me))


@anvil.server.callable(require_user=True)
def progress_merge(items):
    """Lessons finished before signing in (kept in the browser) join the account; the best score wins."""
    me = C.require_user()
    if not isinstance(items, dict):
        return C.fail("Nothing to merge.")
    for lesson_id, score in list(items.items())[:60]:
        if isinstance(lesson_id, str) and ID.match(lesson_id) and isinstance(score, int) and 0 <= score <= 5:
            r = app_tables.progress.get(owner=me, lesson=lesson_id)
            if r is None:
                app_tables.progress.add_row(owner=me, lesson=lesson_id, done=C.now(), score=score, is_demo=False)
            elif score > int(r["score"] or 0):
                r["score"] = score
    return C.ok(lessons=_progress(me))


# ---------------------------------------------------------------- check-ups
def check_dict(r):
    return {"id": r.get_id(), "check": r["check"], "scores": dict(r["scores"] or {}), "result": r["result"] or "",
            "when": C.iso(r["when"])}


@anvil.server.callable(require_user=True)
def checkup_save(check_id, scores, result=""):
    me = C.require_user()
    if not isinstance(check_id, str) or not ID.match(check_id):
        return C.fail("Unknown check-up.")
    if check_id == "safety":
        return C.fail("The safety check is never saved.")
    if not isinstance(scores, dict) or not 0 < len(scores) <= 12:
        return C.fail("No scores to save.")
    clean = {}
    for k, v in scores.items():
        if not isinstance(k, str) or not ID.match(k) or not isinstance(v, (int, float)) or isinstance(v, bool):
            return C.fail("Those scores don't look right.")
        clean[k] = max(0, min(100, int(round(v))))
    r = app_tables.checkups.add_row(owner=me, check=check_id, scores=clean, result=C.text(result, 20), when=C.now(),
                                    is_demo=False)
    return C.ok(item=check_dict(r))


@anvil.server.callable(require_user=True)
def checkups_for(check_id):
    """This member's earlier results for one check-up, newest first (the "last time" line)."""
    me = C.require_user()
    rows = app_tables.checkups.search(tables.order_by("when", ascending=False), owner=me, check=check_id)
    return {"items": [check_dict(r) for r in list(rows)[:10]]}


@anvil.server.callable(require_user=True)
def checkup_delete(item_id):
    me = C.require_user()
    r = C.row_by_id(app_tables.checkups, item_id)
    if r is None or r["owner"] != me:
        return C.fail("That result isn't yours.")
    r.delete()
    return C.ok()


# ---------------------------------------------------------------- home
@anvil.server.callable(require_user=True)
def home_summary():
    """Everything Home shows, in one call."""
    DemoData.ensure_loaded()
    me = C.require_user()
    boxes = list(app_tables.boxes.search(owner=me))
    plan = [plan_dict(r) for r in app_tables.plan_items.search(tables.order_by("added"), owner=me)]
    latest: dict = {}
    for r in app_tables.checkups.search(tables.order_by("when", ascending=False), owner=me):
        if r["check"] not in latest:
            latest[r["check"]] = check_dict(r)
    return {"partner_name": me["partner_name"] or "",
            "boxes": {"sealed": len([b for b in boxes if b["sealed_at"] is not None]),
                      "packed": len([b for b in boxes if b["sealed_at"] is None])},
            "plan": plan, "lessons": _progress(me), "checkups": latest, "week": week_key(),
            "couple": Couple.state_of(me), "evening": Evening.evening_dict(me),
            "good": len(app_tables.couple_notes.search(author=me, kind="good"))}


# ---------------------------------------------------------------- delete my account
@anvil.server.callable(require_user=True)
def delete_my_account(typed):
    """Deletes the member's boxes, plan, progress, check-ups, notes, answers, evenings and the link with a partner,
    keeps their Baloney comments without a name, then deletes the account itself. The member types DELETE to confirm."""
    me = C.require_user()
    if (typed or "").strip().upper() != "DELETE":
        return C.fail("Type DELETE to confirm.")
    if C.is_admin(me) and len([u for u in app_tables.users.search(is_admin=True)]) <= 1:
        return C.fail("You are the only admin. Make someone else an admin first.")
    for table in (app_tables.boxes, app_tables.plan_items, app_tables.progress, app_tables.checkups):
        for r in table.search(owner=me):
            r.delete()
    Couple.forget(me)
    for r in app_tables.baloney.search(user=me):
        r["user"] = None
    me.delete()
    anvil.users.logout()
    return C.ok()
