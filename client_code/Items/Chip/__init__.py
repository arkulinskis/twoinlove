from anvil import *

from ._anvil_designer import ChipTemplate
from ... import state


class Chip(ChipTemplate):
    """A filter / related-link chip. item = {href, label, icon, on}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        state.set_attr(self.link, "href", i.get("href") or "#")
        self.icon.visible = bool(i.get("icon"))
        if i.get("icon"):
            self.icon.classes.add("ic-" + i["icon"])
        self.link.classes["on"] = bool(i.get("on"))
        if i.get("on"):
            state.set_attr(self.link, "aria-current", "page")
