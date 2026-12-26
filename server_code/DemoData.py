"""Demo content, so the admin pages never look empty. Loaded automatically the first time a member opens Home
(ensure_loaded), removed or reloaded from Admin -> Demo data. Removing it is remembered: it doesn't come back.

Demo users have is_demo=True and @example.com emails; they can't sign in (no password). Every demo row is flagged
is_demo=True, so remove() deletes exactly what load() added. Demo Baloney comments never count in the public
Baloney numbers (Baloney.count_of skips is_demo), and demo boxes/plans belong to demo people, so no member sees them:
they fill Admin -> Baloney and the overview numbers.
"""
import datetime as dt

import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C

DEMO_USERS = [
    ("Priya Sharma", "priya.demo@example.com"),
    ("Marco Rossi", "marco.demo@example.com"),
    ("Jen Okafor", "jen.demo@example.com"),
]
# (who or None for a visitor, kind, ref, title, reason, comment, status)
DEMO_BALONEY = [
    (0, "tool", "six-second-kiss", "The six-second kiss", "too-simple",
     "We tried it and laughed through the whole six seconds. Nice, but it didn't fix the fight we were avoiding.", "new"),
    (None, "knot", "tidy-messy", "Tidy one, messy one", "doesnt-fit",
     "We both are messy. The problem is the cat, not each other.", "new"),
    (1, "lesson", "bids", "Bids", "assumes",
     "My partner is deaf, so a lot of the bids examples (calling from the other room) don't apply. Maybe add some?", "heard"),
    (2, "card", "money:3", "Money deck, card 4", "worse",
     "Asking about debts on a date night started a fight. Maybe warn people to do this one on a calm day.", "fixed"),
    (None, "tool", "time-out", "The 20-minute time-out", "wrong",
     "Twenty minutes isn't enough for me, I need an hour. Is that wrong?", "new"),
]
DEMO_BOXES = [
    (0, "The wedding speech", "You joked about my ex in the speech.", "I want jokes about us to be kind.", "forever", "plum"),
    (1, "Moving to Lyon", "I gave up my job to move for yours and never said how hard it was.", "Big moves are decided together.", "together", "lilac"),
]
DEMO_PLAN = [(0, "turn-toward"), (0, "weekly-check-in"), (1, "money-date"), (2, "appreciation")]
# Tables that hold demo rows (each has an is_demo column). Children before parents.
DEMO_TABLES = ["baloney", "boxes", "plan_items"]


def state():
    return C.get_setting("demo", "never")  # "never" | "loaded" | "removed"


def ensure_loaded():
    """Call from the app's main data callables: loads the demo once, unless an admin removed it."""
    if state() == "never":
        _first_load()


@tables.in_transaction
def _first_load():
    """Two first visits at the same moment: the second one waits, looks again and finds the work done."""
    if state() == "never":
        load()


def load():
    remove(remember=False)
    users = []
    for name, email in DEMO_USERS:
        u = app_tables.users.get(email=email) or app_tables.users.add_row(email=email, enabled=False)
        u.update(display_name=name, is_demo=True, signed_up=C.now() - dt.timedelta(days=30))
        users.append(u)
    for i, (who, kind, ref, title, reason, comment, status) in enumerate(DEMO_BALONEY):
        app_tables.baloney.add_row(when=C.now() - dt.timedelta(hours=7 * (len(DEMO_BALONEY) - i)), kind=kind, ref=ref,
                                   title=title, reason=reason, comment=comment,
                                   user=users[who] if who is not None else None, session="demo", status=status,
                                   note="", is_demo=True)
    for who, title, what, keep, lid, color in DEMO_BOXES:
        app_tables.boxes.add_row(owner=users[who], title=title, what=what, keep=keep, lid=lid, color=color,
                                 created=C.now() - dt.timedelta(days=12), sealed_at=C.now() - dt.timedelta(days=11),
                                 opened=0, is_demo=True)
    for who, tool in DEMO_PLAN:
        app_tables.plan_items.add_row(owner=users[who], tool=tool, note="", added=C.now() - dt.timedelta(days=20),
                                      ticks=[], is_demo=True)
    C.set_setting("demo", "loaded")
    return counts()


def remove(remember=True):
    for name in DEMO_TABLES:
        for r in getattr(app_tables, name).search(is_demo=True):
            r.delete()
    for u in app_tables.users.search(is_demo=True):
        u.delete()
    if remember:
        C.set_setting("demo", "removed")
    return counts()


def counts():
    out = {"users": len(app_tables.users.search(is_demo=True))}
    for name in DEMO_TABLES:
        out[name] = len(getattr(app_tables, name).search(is_demo=True))
    return out
