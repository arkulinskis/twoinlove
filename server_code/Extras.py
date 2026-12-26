"""The paid texts: 40 printable cards and 8 longer evenings. They are NOT in this repo (it is public) and never reach a
browser that hasn't paid: an admin imports the private file once (Admin -> Paid texts) into the table paid_packs.

Two ways to have them, both paid once:
  - "Everything for two" (Lifetime, lifetime_config.PRICE): cards + evenings. One of a linked couple buys, both have it.
  - the cards alone (ItemShop product "deck", no account needed). The buyer's link is #deck/my/<Stripe session id>:
    Stripe makes that id long and random, the server checks the payment before it gives anything, and a refund stops it.
Without a Stripe key nothing is for sale and the paid texts stay closed (they are new, so nobody loses anything).
"""
import re

import anvil.server
import anvil.users
from anvil.tables import app_tables

from . import common as C
from . import Couple, ItemShop, Lifetime

PACK = "two-2026"
CARDS, EVENINGS = 40, 8
SAMPLE = [  # free for everyone, and part of the 40
    {"set": "Small things", "q": "Which ordinary moment from this week would you keep, if you could keep only one?"},
    {"set": "Then and now", "q": "What did you believe about love at twenty that you're glad to have dropped?"},
    {"set": "Under the hood", "q": "When you go quiet, what would you like me to know that you can't say right then?"},
    {"set": "What's next", "q": "What's one thing we do only out of habit that you'd happily never do again?"},
]


def pack():
    row = app_tables.paid_packs.get(key=PACK)
    d = row["data"] if row is not None else None
    return d if isinstance(d, dict) and d.get("cards") else None


def has_all(user):
    """Everything for two: bought by this person, or by the partner they are linked with now. Admins too."""
    if user is None:
        return False
    if C.is_admin(user):
        return True
    if not Lifetime.gate_on():
        return False
    return Lifetime.unlocked(user) or _partner_bought(user)


def _partner_bought(user):
    p = Couple.partner_of(user)
    s = Lifetime.settings()
    return p is not None and any(Lifetime._active(r, s) for r in app_tables.lifetime_purchases.search(user=p))


def has_deck(user):
    return has_all(user) or (ItemShop.gate_on() and user is not None and ItemShop._bought(user, "deck"))


def _cards():
    p = pack()
    return [{"set": c["set"], "q": c["q"]} for c in p["cards"]] if p else []


@anvil.server.callable
def extras_status():
    """What the page needs to draw the offer. Says nothing about who paid."""
    user = anvil.users.get_user()
    ready = pack() is not None
    return {"on_sale": ready and Lifetime.gate_on(), "ready": ready, "all": has_all(user), "deck": has_deck(user),
            "price_all": Lifetime.settings()["price"], "price_deck": ItemShop.product("deck")["price"],
            "signed_in": user is not None, "sample": SAMPLE, "n_cards": CARDS, "n_evenings": EVENINGS}


@anvil.server.callable
def deck_cards():
    """The 40 cards for a signed-in person who has them."""
    if not has_deck(anvil.users.get_user()):
        return C.fail("The 40 cards are a paid extra.")
    cards = _cards()
    return C.ok(cards=cards) if cards else C.fail("The cards aren't loaded yet. Please write to us, we'll fix it.")


@anvil.server.callable
def deck_by_link(session_id):
    """The 40 cards for someone who bought them without an account: again and again, on any device, until a refund."""
    sid = C.text(session_id, 120)
    if C.rate_limited("deck_link", 40, 3600):
        return C.fail("Too many tries. Please wait an hour.")
    if not re.fullmatch(r"cs_(live|test)_\w{10,}", sid):
        return C.fail("That link isn't complete. Copy the whole address from the page you got after paying.")
    row = app_tables.item_purchases.get(session=sid)
    if row is None:  # first time, or the tab was closed before the payment was written down: ask Stripe
        r = ItemShop.items_confirm(sid)
        if not r.get("ok"):
            return r
        row = app_tables.item_purchases.get(session=sid)
    if row is None or row["product"] != "deck" or not ItemShop._live(row):
        return C.fail("This link doesn't open the cards. If you were refunded, that's why.")
    cards = _cards()
    return C.ok(cards=cards) if cards else C.fail("The cards aren't loaded yet. Please write to us, we'll fix it.")


@anvil.server.callable(require_user=True)
def evenings_long():
    """The eight longer evenings, for people who have everything."""
    if not has_all(C.require_user()):
        return C.fail("The longer evenings are a paid extra.")
    p = pack()
    return C.ok(evenings=p["evenings"]) if p else C.fail("The evenings aren't loaded yet. Please write to us, we'll fix it.")


# ---------------------------------------------------------------- admin
def check_pack(d):
    """The first thing that's wrong with an imported file, or None."""
    if not isinstance(d, dict):
        return "That isn't the pack file."
    cards, evenings = d.get("cards"), d.get("evenings")
    if not isinstance(cards, list) or len(cards) != CARDS:
        return "The file needs exactly %d cards." % CARDS
    for c in cards:
        if not isinstance(c, dict) or not C.text(c.get("set")) or not 10 <= len(C.text(c.get("q"), 400)) <= 170:
            return "A card has no set name, or its question is too short or too long."
    if not isinstance(evenings, list) or len(evenings) != EVENINGS:
        return "The file needs exactly %d evenings." % EVENINGS
    for e in evenings:
        if not isinstance(e, dict) or not C.text(e.get("name")) or not C.text(e.get("start"), 600) or \
                len(e.get("questions") or []) != 3 or not C.text(e.get("end"), 600):
            return "An evening is missing its name, start, three questions or ending."
    return None


@anvil.server.callable(require_user=True)
def admin_pack():
    C.require_admin()
    row, p = app_tables.paid_packs.get(key=PACK), pack()
    return {"ready": p is not None, "updated": C.iso(row["updated"]) if row is not None else None,
            "first": p["cards"][0]["q"] if p else "", "gate": Lifetime.gate_on()}


@anvil.server.callable(require_user=True)
def admin_pack_import(data):
    C.require_admin()
    wrong = check_pack(data)
    if wrong:
        return C.fail(wrong)
    clean = {"cards": [{"set": C.text(c["set"], 40), "q": C.text(c["q"], 170)} for c in data["cards"]],
             "evenings": [{"name": C.text(e["name"], 60), "start": C.text(e["start"], 600),
                           "questions": [C.text(x, 240) for x in e["questions"]], "end": C.text(e["end"], 600)}
                          for e in data["evenings"]]}
    row = app_tables.paid_packs.get(key=PACK) or app_tables.paid_packs.add_row(key=PACK)
    row.update(data=clean, updated=C.now())
    return C.ok(**admin_pack())
