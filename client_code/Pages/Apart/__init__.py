from anvil import *
import random

import anvil.server

from ._anvil_designer import ApartTemplate
from ... import state, twos, yb

DECKS = ("love-maps", "dreams", "appreciation", "future", "fun", "money")


class Apart(ApartTemplate):
    """#apart: one question, two sealed answers (server: Apart.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.ref = ""
        self.pool = []
        self.panel.add_event_handler("x-changed", self._count)
        self.old_panel.add_event_handler("x-changed", self._load)
        self._load()
        if self.linked:
            self._idea()
            x = twos.extras()
            self.paid_row.visible = False
            self.offer_line.visible = False
            if x["all"] and x["ready"]:
                r = state.call("deck_cards")
                if r:
                    self.paid_pick.items = [("Pick a card", "")] + [("%s: %s" % (c["set"], c["q"]), c["q"]) for c in r["cards"]]
                    self.paid_row.visible = True

    def _load(self, **event_args):
        d = anvil.server.call("apart_list")
        self.linked, self.partner = d["linked"], d["partner"]
        self.alone_part.visible, self.linked_part.visible = not d["linked"], d["linked"]
        self.panel.items = [dict(r, who=d["partner"]) for r in d["rounds"]]
        self.old_panel.items = d["old"]
        self.old_part.visible = bool(d["old"])
        self._count()

    def _count(self, **event_args):
        self.empty.visible = not self.panel.items

    def _idea(self):
        if not self.pool:
            for name in DECKS:
                deck = yb.deck(name)
                self.pool += [(c, "%s:%d" % (name, n)) for n, c in enumerate((deck or {}).get("cards") or []) if "{partner}" not in c]
            random.shuffle(self.pool)
        q, self.ref = self.pool.pop()
        self.q_box.text = q

    @handle("idea_button", "click")
    def idea_button_click(self, **event_args):
        self._idea()

    @handle("paid_pick", "change")
    def paid_pick_change(self, **event_args):
        if self.paid_pick.selected_value:
            self.q_box.text, self.ref = self.paid_pick.selected_value, ""

    @handle("ask_button", "click")
    def ask_button_click(self, **event_args):
        r = state.call("apart_start", self.q_box.text or "", self.ref)
        if r:
            state.toast("On the table for both of you.", "ok")
            self._idea()
            self._load()
