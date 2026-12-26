"""Reviews of the tools by a named, licensed professional (Admin -> Reviews).

Nobody has reviewed anything yet, and the app says nothing about it: a review shows on a tool's page only when an admin
has filled in every field and switched it on. There is no "review pending" and no default text.
"""
import datetime as dt
import re

import anvil.server
from anvil.tables import app_tables

from . import common as C

REF = re.compile(r"^(tool|page)/[a-z0-9][a-z0-9-]{1,40}$")
FIELDS = {"name": 80, "title": 120, "licence": 120, "reviewed_on": 10, "what": 600}
WORDS = {"name": "their full name", "title": "their profession", "licence": "their licence or register number and who issued it",
         "reviewed_on": "the date of the review (like 2027-01-31)", "what": "what exactly they reviewed"}


def _missing(v):
    for k in FIELDS:
        if len(v.get(k) or "") < 3:
            return k
    try:
        day = dt.date.fromisoformat(v["reviewed_on"])
    except ValueError:
        return "reviewed_on"
    return "reviewed_on" if day > C.now().date() else None


def _dict(r):
    return dict({k: r[k] or "" for k in FIELDS}, ref=r["ref"], published=bool(r["published"]))


@anvil.server.callable
def reviews_public():
    """{ref: review} for complete, switched-on reviews only."""
    out = {}
    for r in app_tables.tool_reviews.search(published=True):
        d = _dict(r)
        if _missing(d) is None:
            out[d["ref"]] = {k: d[k] for k in FIELDS}
    return out


@anvil.server.callable(require_user=True)
def admin_reviews():
    C.require_admin()
    return {"items": {r["ref"]: _dict(r) for r in app_tables.tool_reviews.search()}}


@anvil.server.callable(require_user=True)
def admin_review_save(ref, values, publish):
    C.require_admin()
    if not isinstance(ref, str) or not REF.match(ref) or not isinstance(values, dict):
        return C.fail("Choose a tool first.")
    clean = {k: C.text(values.get(k), n, multiline=k == "what") for k, n in FIELDS.items()}
    missing = _missing(clean)
    if publish and missing:
        return C.fail("Before this can be shown, fill in %s." % WORDS[missing])
    row = app_tables.tool_reviews.get(ref=ref) or app_tables.tool_reviews.add_row(ref=ref)
    row.update(published=bool(publish), updated=C.now(), **clean)
    return C.ok(item=_dict(row))


@anvil.server.callable(require_user=True)
def admin_review_delete(ref):
    C.require_admin()
    row = app_tables.tool_reviews.get(ref=ref)
    if row is not None:
        row.delete()
    return C.ok()
