from anvil import *

from ._anvil_designer import BarTemplate
from ... import state


class Bar(BarTemplate):
    """One result bar of a check-up. item = {name, value 0..100, text, tone ('low'|'mid'|'high'|'plain')}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        v = max(0, min(100, int(self.item.get("value") or 0)))
        self.value.text = "%d" % v
        self.fill.style["width"] = "%d%%" % max(v, 3)
        self.fill.classes.add("tone-" + (self.item.get("tone") or "plain"))
        state.set_attr(self.track, "role", "img")
        state.set_attr(self.track, "aria-label", "%s: %d out of 100" % (self.item.get("name"), v))
        self.text.visible = bool(self.item.get("text"))
