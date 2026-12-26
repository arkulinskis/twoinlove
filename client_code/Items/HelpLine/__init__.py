from anvil import *

from ._anvil_designer import HelpLineTemplate
from ... import state


class HelpLine(HelpLineTemplate):
    """One help line (helplines.py). item = {where, name, how, href, note, page}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        href = self.item.get("href") or "#safety"
        state.set_attr(self.link, "href", href)
        self.page.visible = not href.startswith("http")  # otherwise the big link is the official page already
        state.set_attr(self.page, "href", self.item.get("page") or href)
        state.set_attr(self.page, "aria-label", "Official page of " + self.item["name"])
        if href.startswith("http"):
            state.set_attr(self.link, "target", "_blank")
            state.set_attr(self.link, "rel", "noopener noreferrer")
        self.note.visible = bool(self.item.get("note"))
