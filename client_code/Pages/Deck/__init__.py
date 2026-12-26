from anvil import *
import json

import anvil.server
from anvil.js import window

from ._anvil_designer import DeckTemplate
from ... import items, lifetime, state, twos


class Deck(DeckTemplate):
    """#deck: 4 free cards for everyone, 40 for owners, #deck/my/<checkout id> for people who bought without an account.
    The 40 texts are never in this repo or on the page before the server has seen the payment (Extras.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        args = list(args)
        x = twos.extras(refresh=True)
        self.size = "letter" if str(window.navigator.language) in ("en-US", "en-CA", "fr-CA", "es-MX") else "a4"
        self.cards, self.full = x["sample"], False
        self.note.visible = self.keep_part.visible = False
        if len(args) > 1 and args[0] == "my":
            r = anvil.server.call("deck_by_link", args[1])
            self._got(r)
            self.keep_part.visible = self.full
        elif x["deck"] and x["ready"]:
            self._got(anvil.server.call("deck_cards"))
        self.lead.text = ("Your cards. Print them on A4 or Letter, cut, fold and leave them where you eat." if self.full else
                          "Questions for the kitchen table, away from the screen. Try four for free.")
        self.print_button.text = "Print all 40 cards" if self.full else "Print the four free cards"
        self.dom_nodes["list_h"].textContent = "All 40 questions" if self.full else "The four free cards"
        self.offer_part.visible = x["on_sale"] and not (x["all"] or self.full)
        self.soon_part.visible = not x["on_sale"] and not self.full
        self.price_deck.text, self.price_all.text = "$%d once" % x["price_deck"], "$%d once" % x["price_all"]
        self.panel.items = self.cards
        self._draw()

    def _got(self, r):
        if r.get("ok") is False:
            self.note.text, self.note.visible = r.get("error"), True
        else:
            self.cards, self.full = r["cards"], True

    def _draw(self):
        for b, k in ((self.a4, "a4"), (self.letter, "letter")):
            b.role = ["seg", "on"] if self.size == k else ["seg"]
            state.set_control_attr(b, "aria-pressed", "true" if self.size == k else "false")

    @handle("a4", "click")
    def a4_click(self, **event_args):
        self.size = "a4"
        self._draw()

    @handle("letter", "click")
    def letter_click(self, **event_args):
        self.size = "letter"
        self._draw()

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.TW.printDeck(json.dumps(self.cards), self.size)

    @handle("keep_button", "click")
    def keep_button_click(self, **event_args):
        twos.copy(str(window.location.href))

    @handle("deck_button", "click")
    def deck_button_click(self, **event_args):
        items.offer("deck", back="#deck")

    @handle("all_button", "click")
    def all_button_click(self, **event_args):
        lifetime.offer()
