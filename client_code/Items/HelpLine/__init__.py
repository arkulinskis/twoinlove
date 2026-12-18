from anvil import *

from ._anvil_designer import HelpLineTemplate
from ... import state


class HelpLine(HelpLineTemplate):
    """One help line on #safety. item = {where, name, how, href, note}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        state.set_attr(self.link, "href", self.item.get("href") or "#safety")
        if (self.item.get("href") or "").startswith("http"):
            state.set_attr(self.link, "target", "_blank")
            state.set_attr(self.link, "rel", "noopener")
        self.note.visible = bool(self.item.get("note"))
