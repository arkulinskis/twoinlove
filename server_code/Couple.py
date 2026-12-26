"""Two linked accounts, and the only things that ever pass between them.

Safety first: assume one of the two may be afraid of the other.
  - A link needs three steps by two people: A makes a one-time code, B enters it and says yes, A says yes to B.
    Nobody can look a person up by email, and nothing links by itself.
  - Either of the two can end the link at once. No reason is asked, no message is sent.
  - Everything is private until its author shares that one thing, and confirms it. Things written before the two
    linked can never be shared. When a link ends, everything goes back to its author and is private again.
  - `visible_from(author, link)` is the ONLY place that decides what a partner may read. "What your partner can see"
    and the partner's own page both come from it, so the two can't disagree.
  - The partner never gets: boxes, knots, check-ups, the grow plan, lessons, Baloney comments, the days only one of
    them picked, purchases, or when the other was last here. No read receipts, in either direction.
"""
import datetime as dt
import hashlib
import random

import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

from . import common as C

CODE_CHARS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # no I, L, O, 0, 1: easy to read out loud
CODE_HOURS = 24
KINDS = ("note", "good", "thanks")
MAX_NOTES = 300
BAD_CODE = "That code doesn't work. It may be used, more than a day old, or mistyped."
NOT_LINKED = "You aren't linked with anyone."


def public_name(user):
    """The name the other person sees: only one that was typed, never built from an email address."""
    try:
        name = C.text(user["display_name"], 60) if user is not None else ""
    except Exception:  # the account is gone
        name = ""
    return "Your partner" if not name or "@" in name else name


# ---------------------------------------------------------------- the link
def _links(user, *statuses):
    return [r for s in statuses for side in ("a", "b") for r in app_tables.couple_links.search(**{side: user, "status": s})]


def active_link(user):
    if user is None:
        return None
    rows = _links(user, "linked")
    return rows[0] if rows else None


def partner_of(user, link=None):
    link = link or active_link(user)
    if link is None:
        return None
    return link["b"] if link["a"] == user else link["a"]


def _hash(code):
    clean = "".join(ch for ch in str(code or "").upper() if ch in CODE_CHARS)
    return hashlib.sha256(("twoinlove-link|" + clean).encode()).hexdigest() if len(clean) == 10 else None


def _drop_pending(user):
    for r in _links(user, "code", "asked"):
        r.delete()


def _expired(row):
    return row["expires"] is None or C.now() > row["expires"]


def state_of(user):
    link = active_link(user)
    if link is not None:
        return {"linked": True, "partner": public_name(partner_of(user, link)), "since": C.iso(link["linked_at"])[:10],
                "pending": None, "who": ""}
    for r in _links(user, "code", "asked"):
        if _expired(r):
            r.delete()
        elif r["status"] == "code":
            return {"linked": False, "partner": "", "since": "", "pending": "code", "who": ""}
        elif r["a"] == user:
            return {"linked": False, "partner": "", "since": "", "pending": "answer", "who": public_name(r["b"])}
        else:
            return {"linked": False, "partner": "", "since": "", "pending": "asked", "who": public_name(r["a"])}
    return {"linked": False, "partner": "", "since": "", "pending": None, "who": ""}


@anvil.server.callable(require_user=True)
def couple_state():
    return state_of(C.require_user())


@anvil.server.callable(require_user=True)
@tables.in_transaction
def couple_code():
    """A new one-time code. It is shown once and only its hash is kept; an older unused code stops working."""
    me = C.require_user()
    if active_link(me) is not None:
        return C.fail("You are already linked. End that link first.")
    if C.rate_limited("couple_code", 20, 3600):
        return C.fail("That's a lot of codes. Try again in an hour.")
    _drop_pending(me)
    pick = random.SystemRandom()
    code = "".join(pick.choice(CODE_CHARS) for _ in range(10))
    app_tables.couple_links.add_row(a=me, status="code", code_hash=_hash(code), created=C.now(),
                                    expires=C.now() + dt.timedelta(hours=CODE_HOURS))
    return C.ok(code=code[:5] + "-" + code[5:], hours=CODE_HOURS)


def _by_code(me, code):
    """(row, error). The same answer for every code that doesn't work, so a wrong guess teaches nothing."""
    if C.rate_limited("couple_try", 12, 3600):
        return None, C.fail("Too many tries. Wait an hour, or ask for a new code.")
    h = _hash(code)
    row = app_tables.couple_links.get(code_hash=h, status="code") if h else None
    if row is None or _expired(row) or row["a"] is None:
        return None, C.fail(BAD_CODE)
    if row["a"] == me:
        return None, C.fail("This is your own code. The other person enters it, in their own account.")
    return row, None


@anvil.server.callable(require_user=True)
def couple_look(code):
    """Whose code is this? Shown before anything is agreed; the other person isn't told that you looked."""
    me = C.require_user()
    if active_link(me) is not None:
        return C.fail("You are already linked. End that link first.")
    row, err = _by_code(me, code)
    return err or C.ok(who=public_name(row["a"]))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def couple_accept(code):
    """The second person says yes. Still nothing is linked: the one who made the code has to agree too."""
    me = C.require_user()
    if active_link(me) is not None:
        return C.fail("You are already linked. End that link first.")
    row, err = _by_code(me, code)
    if err:
        return err
    if active_link(row["a"]) is not None:
        return C.fail(BAD_CODE)
    _drop_pending(me)
    row.update(b=me, status="asked", code_hash=None, expires=C.now() + dt.timedelta(hours=CODE_HOURS))
    return C.ok(state=state_of(me))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def couple_confirm(yes):
    """The one who made the code says yes or no to the person who entered it."""
    me = C.require_user()
    rows = [r for r in app_tables.couple_links.search(a=me, status="asked") if not _expired(r)]
    if not rows:
        return C.fail("There's nothing to answer. The request may be more than a day old.")
    row = rows[0]
    if not yes:
        row.delete()
        return C.ok(state=state_of(me))
    if row["b"] is None or active_link(me) is not None or active_link(row["b"]) is not None:
        row.delete()
        return C.fail("That link isn't possible any more.")
    row.update(status="linked", linked_at=C.now(), expires=None)
    _drop_pending(row["b"])
    _drop_pending(me)
    return C.ok(state=state_of(me))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def couple_cancel():
    """Take back a code, or a yes that hasn't been answered."""
    me = C.require_user()
    _drop_pending(me)
    return C.ok(state=state_of(me))


def end_link(link):
    """Everything goes back to the person who wrote it, private. Nobody loses their own words."""
    link.update(status="ended", ended_at=C.now(), code_hash=None)
    for r in app_tables.couple_notes.search(link=link):
        r.update(shared=False, shared_at=None)
    for r in app_tables.apart_rounds.search(link=link, status="open"):
        r["status"] = "ended"
    for r in app_tables.evening_plans.search(link=link):
        r["link"] = None


@anvil.server.callable(require_user=True)
@tables.in_transaction
def couple_unlink():
    me = C.require_user()
    link = active_link(me)
    if link is None:
        return C.fail(NOT_LINKED)
    end_link(link)
    return C.ok(state=state_of(me))


# ---------------------------------------------------------------- notes, the good list, thank-yous
def _day(v):
    return (C.iso(v) or "")[:10]


def note_dict(r, link):
    """A note for its AUTHOR."""
    return {"id": r.get_id(), "kind": r["kind"], "text": r["text"] or "", "day": _day(r["created"]),
            "shared": is_shared(r, link), "can_share": can_share(r, link)}


def is_shared(r, link):
    return bool(link is not None and link["status"] == "linked" and r["shared"] and r["link"] == link)


def can_share(r, link):
    """Only while linked, and only what was written after the two linked."""
    return bool(link is not None and r["created"] and link["linked_at"] and r["created"] > link["linked_at"])


def _my_note(me, note_id):
    r = C.row_by_id(app_tables.couple_notes, note_id)
    return r if r is not None and r["author"] == me else None


@anvil.server.callable(require_user=True)
def notes_mine(kind=None):
    me = C.require_user()
    link = active_link(me)
    rows = app_tables.couple_notes.search(tables.order_by("created", ascending=False), author=me)
    return {"linked": link is not None, "partner": public_name(partner_of(me, link)) if link else "",
            "items": [note_dict(r, link) for r in rows if kind is None or r["kind"] == kind]}


@anvil.server.callable(require_user=True)
@tables.in_transaction
def note_add(kind, text, share=False, confirmed=False):
    """Private unless share=True, and sharing needs confirmed=True: the page asks once more before it sends that."""
    me = C.require_user()
    text = C.text(text, 1500 if kind == "note" else 400, multiline=kind == "note")
    if kind not in KINDS:
        return C.fail("That can't be saved here.")
    if len(text) < 2:
        return C.fail("Write a few words first.")
    if len(app_tables.couple_notes.search(author=me)) >= MAX_NOTES:
        return C.fail("You have %d lines and notes. Delete some before adding more." % MAX_NOTES)
    link = active_link(me)
    if share and link is None:
        return C.fail(NOT_LINKED + " It wasn't saved. Choose \"Only me\" to keep it.")
    if share and confirmed is not True:
        return C.fail("Please confirm first that your partner may read this.")
    share = bool(share)
    now = C.now()
    r = app_tables.couple_notes.add_row(author=me, link=link if share else None, kind=kind, text=text, shared=share,
                                        shared_at=now if share else None, created=now)
    return C.ok(item=note_dict(r, link))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def note_share(note_id, on, confirmed=False):
    me = C.require_user()
    r = _my_note(me, note_id)
    if r is None:
        return C.fail("That isn't yours, or it's already gone.")
    link = active_link(me)
    if not on:
        r.update(shared=False, shared_at=None, link=None)
        return C.ok(item=note_dict(r, link))
    if link is None:
        return C.fail(NOT_LINKED)
    if not can_share(r, link):
        return C.fail("You wrote this before you linked, so it stays yours. Write it again if you want to share it.")
    if confirmed is not True:
        return C.fail("Please confirm first that your partner may read this.")
    r.update(shared=True, shared_at=C.now(), link=link)
    return C.ok(item=note_dict(r, link))


@anvil.server.callable(require_user=True)
def note_delete(note_id):
    me = C.require_user()
    r = _my_note(me, note_id)
    if r is None:
        return C.fail("That isn't yours, or it's already gone.")
    r.delete()
    return C.ok()


# ---------------------------------------------------------------- the one rule about who reads what
def visible_from(author, link):
    """What the OTHER person of this link can read from `author` right now, and nothing else."""
    if link is None or link["status"] != "linked" or author not in (link["a"], link["b"]):
        return []
    out = [{"kind": r["kind"], "id": r.get_id(), "text": r["text"] or "", "title": "", "day": _day(r["shared_at"])}
           for r in app_tables.couple_notes.search(tables.order_by("shared_at", ascending=False), link=link, author=author,
                                                   shared=True)]
    from . import Apart
    out += Apart.opened_answers(author, link)
    return out


@anvil.server.callable(require_user=True)
def couple_view():
    """#shared in one call: the link, what my partner can see from me, and what I can see from my partner."""
    me = C.require_user()
    link = active_link(me)
    from . import Evening
    return {"state": state_of(me), "my_name": public_name(me) if link or C.text(me["display_name"]) else "",
            "from_me": visible_from(me, link), "from_partner": visible_from(partner_of(me, link), link) if link else [],
            "days": Evening.common_days(me, link)}


@anvil.server.callable(require_user=True)
def good_list():
    me = C.require_user()
    link = active_link(me)
    theirs = [dict(v, mine=False) for v in (visible_from(partner_of(me, link), link) if link else []) if v["kind"] == "good"]
    mine = [dict(n, mine=True) for n in notes_mine("good")["items"]]
    return {"linked": link is not None, "partner": public_name(partner_of(me, link)) if link else "",
            "items": sorted(mine + theirs, key=lambda n: n["day"], reverse=True)}


# ---------------------------------------------------------------- the account is being deleted
def forget(me):
    """Remove everything of this person from the shared side, and the link with it."""
    link = active_link(me)
    if link is not None:
        end_link(link)
    for r in app_tables.apart_answers.search(author=me):
        r.delete()
    for r in app_tables.couple_notes.search(author=me):
        r.delete()
    for r in app_tables.evening_plans.search(owner=me):
        r.delete()
    for side, other in (("a", "b"), ("b", "a")):
        for r in list(app_tables.couple_links.search(**{side: me})):
            if r["status"] != "ended" or r[other] is None:
                for rnd in app_tables.apart_rounds.search(link=r):
                    if not app_tables.apart_answers.search(round=rnd):
                        rnd.delete()
                r.delete()
            else:
                r[side] = None
