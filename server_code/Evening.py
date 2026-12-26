"""Ten-minute evening (#evening): the days a person picked, and the evenings they ticked.

When two people are linked, each still picks their own days. The other one only learns the days they have in common, so
nobody can put an evening in someone else's week, and "I didn't pick Thursday" never has to be explained.
A missed evening is not counted or shown anywhere. No emails and no push messages: only a calendar file on request.
"""
import re

import anvil.server
from anvil.tables import app_tables

from . import common as C
from . import Couple

DAYS = ("MO", "TU", "WE", "TH", "FR", "SA", "SU")


def _row(user):
    rows = list(app_tables.evening_plans.search(owner=user))
    return rows[0] if rows else None


def _days(user):
    r = _row(user)
    return [d for d in DAYS if r is not None and d in (r["days"] or [])]


def common_days(me, link):
    if link is None:
        return []
    theirs = _days(Couple.partner_of(me, link))
    return [d for d in _days(me) if d in theirs]


def evening_dict(me):
    r = _row(me)
    link = Couple.active_link(me)
    return {"days": _days(me), "time": (r["time"] if r is not None else "") or "20:30", "linked": link is not None,
            "partner": Couple.public_name(Couple.partner_of(me, link)) if link else "", "both": common_days(me, link),
            "had": sorted((r["had"] if r is not None else None) or [])}


@anvil.server.callable(require_user=True)
def evening_get():
    return evening_dict(C.require_user())


def _change(me, **values):
    r = _row(me)
    if r is None:
        r = app_tables.evening_plans.add_row(owner=me, days=[], time="20:30", had=[], updated=C.now())
    r.update(link=Couple.active_link(me), updated=C.now(), **values)


@anvil.server.callable(require_user=True)
def evening_save(days, time):
    me = C.require_user()
    if not isinstance(days, (list, tuple)) or any(d not in DAYS for d in days):
        return C.fail("Pick days from the week.")
    if not isinstance(time, str) or not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", time):
        return C.fail("Give a time like 20:30.")
    _change(me, days=[d for d in DAYS if d in days], time=time)
    return C.ok(**evening_dict(me))


@anvil.server.callable(require_user=True)
def evening_had(day, on=True):
    """Tick an evening for yourself. Only you see your ticks."""
    me = C.require_user()
    if not isinstance(day, str) or not re.fullmatch(r"20\d\d-[01]\d-[0-3]\d", day):
        return C.fail("That date doesn't look right.")
    r = _row(me)
    had = {d for d in ((r["had"] if r is not None else None) or []) if d != day}
    if on:
        had.add(day)
    _change(me, had=sorted(had)[-400:])
    return C.ok(**evening_dict(me))
