from anvil import *
import random

from ._anvil_designer import CardsTemplate
from ... import router, state, yb


class Cards(CardsTemplate):
    """#cards, #cards/<deck>: one card at a time from a deck (back, next, shuffle), with {partner} filled in."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        decks = yb.decks()
        want = list(args)[0] if args else decks[0]["id"]
        d = yb.deck(want) or yb.deck(decks[0]["id"])
        self.d = d
        self.page_title = d["name"] + " cards"
        self.chips_panel.items = [{"href": router.href("cards", x["id"]), "label": x["name"], "on": x["id"] == d["id"]}
                                  for x in decks]
        self.deck_line.text = d["line"]
        self.order = list(range(len(d["cards"])))
        self.i = 0
        state.live(self.text)
        self._draw()

    def _draw(self):
        n = self.order[self.i]
        self.deck_name.text = self.d["name"]
        self.text.text = yb.fill(self.d["cards"][n])
        self.pos.text = "%d of %d" % (self.i + 1, len(self.order))
        self.prev_button.enabled = self.i > 0
        self.baloney.ref = "%s:%d" % (self.d["id"], n)
        self.baloney.title = "%s deck, card %d" % (self.d["name"], n + 1)
        self.card.classes["flip"] = self.i % 2 == 1  # the card turns a little each time (CSS)

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        self.i = (self.i + 1) % len(self.order)
        self._draw()

    @handle("prev_button", "click")
    def prev_button_click(self, **event_args):
        if self.i > 0:
            self.i -= 1
            self._draw()

    @handle("shuffle_button", "click")
    def shuffle_button_click(self, **event_args):
        random.shuffle(self.order)
        self.i = 0
        self._draw()
        state.toast("Shuffled", "ok")
