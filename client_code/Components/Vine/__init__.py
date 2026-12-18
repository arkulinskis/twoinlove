from anvil import *
import anvil.js

from ._anvil_designer import VineTemplate
from ... import state


class Vine(VineTemplate):
    """Two stems growing together in a pot: each heart ticked in the grow plan adds a leaf (11 = in full bloom).
    Property level (0..11). Leaves show by CSS (--lvl against each leaf's --i)."""

    def __init__(self, **properties):
        self._level = 0
        super().__init__(**properties)
        self._draw()

    @property
    def level(self):
        return self._level

    @level.setter
    def level(self, value):
        self._level = max(0, min(11, int(value or 0)))
        self._draw()

    def _draw(self):
        box = getattr(self, "box", None)
        if box is None:
            return
        anvil.js.get_dom_node(box).style.setProperty("--lvl", str(self._level))
        state.set_attr(box, "aria-label", "Your vine has %d of 11 leaves" % self._level)
