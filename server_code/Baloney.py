"""The Baloney button: anyone (signed in or not) can say a piece of advice is baloney, pick why and add a comment.

Counts are public (real rows only, demo rows never count); the comments themselves are only for admins
(Admin -> Baloney), who mark them heard / fixed and keep a private note. `kind` + `ref` name the advice:
knot/<id>, tool/<id>, lesson/<id>, card/<deck>:<n>, check/<id>, box/ritual, tip/<n>.
"""
import hashlib

import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C

KINDS = {"knot", "tool", "lesson", "card", "check", "box", "tip", "page"}
REASONS = {
    "doesnt-fit": "Doesn't fit us",
    "too-simple": "Too simple for real life",
    "wrong": "I think it's wrong",
    "assumes": "Assumes too much about us",
    "worse": "Could make things worse",
    "other": "Something else",
}
STATUSES = ("new", "heard", "fixed")


def _session():
    """A short hash of the browser session, so admins can see repeats without knowing who it was."""
    sid = str(getattr(anvil.server, "get_session_id", lambda: "")() or "")
    return hashlib.sha256(("yb-baloney|" + sid).encode()).hexdigest()[:12] if sid else ""


def _clean_ref(kind, ref):
    kind = C.text(kind, 12).lower()
    ref = C.text(ref, 80)
    if kind not in KINDS or not ref:
        return None, None
    return kind, ref


def count_of(kind, ref):
    return len(app_tables.baloney.search(kind=kind, ref=ref, is_demo=False))


@anvil.server.callable
def baloney_count(kind, ref):
    """How many real people called baloney on this piece of advice (public)."""
    kind, ref = _clean_ref(kind, ref)
    if kind is None:
        return C.fail("Unknown advice.")
    return C.ok(count=count_of(kind, ref))


@anvil.server.callable
def baloney_send(kind, ref, title, reason, comment=""):
    """Call baloney. Works signed out too; at most 12 an hour per browser session."""
    kind, ref = _clean_ref(kind, ref)
    if kind is None:
        return C.fail("Unknown advice.")
    if reason not in REASONS:
        return C.fail("Pick why it's baloney.")
    comment = C.text(comment, 800, multiline=True)
    if reason == "other" and len(comment) < 3:
        return C.fail("Tell us a little more in the comment box.")
    if C.rate_limited("baloney", 12, 3600):
        return C.fail("That's a lot of baloney for one hour. Try again later.")
    app_tables.baloney.add_row(when=C.now(), kind=kind, ref=ref, title=C.text(title, 140), reason=reason,
                               comment=comment, user=C.me(), session=_session(), status="new", note="",
                               is_demo=False)
    return C.ok(count=count_of(kind, ref))


def _row(r):
    u = r["user"]
    return {"id": r.get_id(), "when": C.iso(r["when"]), "kind": r["kind"], "ref": r["ref"], "title": r["title"] or "",
            "reason": r["reason"], "reason_label": REASONS.get(r["reason"], r["reason"] or ""),
            "comment": r["comment"] or "", "who": C.name_of(u) if u is not None else "A visitor",
            "status": r["status"] or "new", "note": r["note"] or "", "demo": bool(r["is_demo"])}


@anvil.server.callable(require_user=True)
def admin_baloney(status=None):
    """Admin -> Baloney: every comment (newest first), counts by status and the most-called advice."""
    C.require_admin()
    rows = list(app_tables.baloney.search(tables.order_by("when", ascending=False)))
    counts = {s: 0 for s in STATUSES}
    top: dict = {}
    for r in rows:
        counts[r["status"] or "new"] = counts.get(r["status"] or "new", 0) + 1
        key = "%s/%s" % (r["kind"], r["ref"])
        if key not in top:
            top[key] = {"kind": r["kind"], "ref": r["ref"], "title": r["title"] or key, "n": 0}
        top[key]["n"] += 1
    if status in STATUSES:
        rows = [r for r in rows if (r["status"] or "new") == status]
    most = sorted(top.values(), key=lambda t: -t["n"])[:8]
    return {"items": [_row(r) for r in rows[:300]], "counts": counts, "total": sum(counts.values()), "top": most}


@anvil.server.callable(require_user=True)
def admin_baloney_set(row_id, status, note=""):
    C.require_admin()
    r = C.row_by_id(app_tables.baloney, row_id)
    if r is None:
        return C.fail("That comment no longer exists.")
    if status not in STATUSES:
        return C.fail("Unknown status.")
    r.update(status=status, note=C.text(note, 1000, multiline=True))
    return C.ok(item=_row(r))


@anvil.server.callable(require_user=True)
def admin_baloney_delete(row_id):
    C.require_admin()
    r = C.row_by_id(app_tables.baloney, row_id)
    if r is None:
        return C.fail("That comment no longer exists.")
    r.delete()
    return C.ok()


def new_count():
    return len(app_tables.baloney.search(status="new"))
