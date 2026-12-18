from anvil import *

from ._anvil_designer import CardTemplate
from ... import state


class Card(CardTemplate):
    """A link card used everywhere (knots, tools, lessons, check-ups, decks, search results).
    item = {href, name, line, meta, icon, tone}; tone "urgent" or "done" tints it."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        state.set_attr(self.link, "href", i.get("href") or "#")
        self.icon.classes.add("ic-" + (i.get("icon") or "heart"))
        self.meta.visible = bool(i.get("meta"))
        self.line.visible = bool(i.get("line"))
        if i.get("tone"):
            self.link.classes.add("tone-" + i["tone"])
