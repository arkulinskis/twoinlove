"""Answer apart, open together (#apart): both answer one question alone; both answers open when both are in.

Until then the server gives a person their OWN answer and the word "waiting", and says nothing about the other: not
that an answer exists, not how long it is, not when it came. A reply looks exactly the same whether the other has
answered or not. (Once you have answered yourself and it still waits, you can work out the rest. The page says so.)
"Open" is worked out from the answers each time and never stored, so two people pressing at once can't miss each other.
"""
import re

import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Couple

MAX_OPEN = 3
REF = re.compile(r"^[a-z0-9-]{2,30}:\d{1,3}$")
GONE = "That question isn't there any more."


def _answers(rnd):
    return list(app_tables.apart_answers.search(round=rnd))


def _is_open(rnd, link):
    who = [a["author"] for a in _answers(rnd)]
    return rnd["status"] == "open" and link["a"] in who and link["b"] in who


def _round(me, round_id):
    """(round, link) when this round belongs to my CURRENT link; else (None, None)."""
    link = Couple.active_link(me)
    r = C.row_by_id(app_tables.apart_rounds, round_id)
    if link is None or r is None or r["link"] != link:
        return None, None
    return r, link


def round_dict(rnd, link, me):
    mine = app_tables.apart_answers.get(round=rnd, author=me)
    out = {"id": rnd.get_id(), "question": rnd["question"], "day": Couple._day(rnd["created"]),
           "state": "skipped" if rnd["status"] == "skipped" else "waiting", "mine": mine["text"] if mine is not None else None}
    if _is_open(rnd, link):
        theirs = app_tables.apart_answers.get(round=rnd, author=Couple.partner_of(me, link))
        if theirs is not None and mine is not None:
            out.update(state="open", theirs=None if theirs["taken_back"] else theirs["text"], mine_back=bool(mine["taken_back"]))
    return out


def opened_answers(author, link):
    """For Couple.visible_from: this author's answers that the other can read now."""
    out = []
    for rnd in app_tables.apart_rounds.search(tables.order_by("created", ascending=False), link=link, status="open"):
        a = app_tables.apart_answers.get(round=rnd, author=author)
        if a is not None and not a["taken_back"] and _is_open(rnd, link):
            out.append({"kind": "answer", "id": rnd.get_id(), "title": rnd["question"], "text": a["text"],
                        "day": Couple._day(rnd["created"])})
    return out


@anvil.server.callable(require_user=True)
def apart_list():
    """The questions of the current link, and my own old answers from links that ended (only mine)."""
    me = C.require_user()
    link = Couple.active_link(me)
    rounds, old = [], []
    if link is not None:
        rounds = [round_dict(r, link, me) for r in
                  app_tables.apart_rounds.search(tables.order_by("created", ascending=False), link=link)]
    for a in app_tables.apart_answers.search(tables.order_by("created", ascending=False), author=me):
        if a["round"] is not None and a["round"]["link"] != link:
            old.append({"id": a.get_id(), "question": a["round"]["question"], "text": a["text"], "day": Couple._day(a["created"])})
    return {"linked": link is not None, "partner": Couple.public_name(Couple.partner_of(me, link)) if link else "",
            "rounds": rounds, "old": old}


@anvil.server.callable(require_user=True)
@tables.in_transaction
def apart_start(question, ref=""):
    """Put a question on the table for both. The other one simply finds it there; nobody is sent anything."""
    me = C.require_user()
    link = Couple.active_link(me)
    if link is None:
        return C.fail(Couple.NOT_LINKED)
    question = C.text(question, 240)
    if len(question) < 8:
        return C.fail("Write the question out (at least 8 characters).")
    still = [r for r in app_tables.apart_rounds.search(link=link, status="open") if not _is_open(r, link)]
    if len(still) >= MAX_OPEN:
        return C.fail("There are %d questions on the table already. Answer or put one away first." % MAX_OPEN)
    r = app_tables.apart_rounds.add_row(link=link, question=question, ref=ref if REF.match(str(ref or "")) else "",
                                        status="open", created=C.now())
    return C.ok(round=round_dict(r, link, me))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def apart_answer(round_id, text, confirmed=False):
    me = C.require_user()
    r, link = _round(me, round_id)
    if r is None or r["status"] != "open":
        return C.fail(GONE)
    text = C.text(text, 2000, multiline=True)
    if len(text) < 2:
        return C.fail("Write a few words first.")
    if confirmed is not True:
        return C.fail("Please confirm first that your partner may read this once both answers are in.")
    if _is_open(r, link):
        return C.fail("Both answers are open already, so they can't be changed.")
    mine = app_tables.apart_answers.get(round=r, author=me)
    if mine is None:
        app_tables.apart_answers.add_row(round=r, author=me, text=text, created=C.now(), taken_back=False)
    else:
        mine["text"] = text
    return C.ok(round=round_dict(r, link, me))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def apart_withdraw(round_id):
    """Before opening: the answer is deleted. After opening: the other can't read it from now on."""
    me = C.require_user()
    r, link = _round(me, round_id)
    mine = app_tables.apart_answers.get(round=r, author=me) if r is not None else None
    if mine is None:
        return C.fail("You have no answer here to take back.")
    opened = _is_open(r, link)
    if opened:
        mine["taken_back"] = True
    else:
        mine.delete()
    return C.ok(opened=opened, round=round_dict(r, link, me))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def apart_skip(round_id):
    """Put a question away before it opens. Both answers stay closed for good; the page doesn't say who did it."""
    me = C.require_user()
    r, link = _round(me, round_id)
    if r is None or r["status"] != "open" or _is_open(r, link):
        return C.fail(GONE)
    r["status"] = "skipped"
    return C.ok(round=round_dict(r, link, me))


@anvil.server.callable(require_user=True)
def apart_old_delete(answer_id):
    me = C.require_user()
    a = C.row_by_id(app_tables.apart_answers, answer_id)
    if a is None or a["author"] != me or (a["round"] is not None and a["round"]["link"] == Couple.active_link(me)):
        return C.fail("That isn't yours, or it's already gone.")
    a.delete()
    return C.ok()
