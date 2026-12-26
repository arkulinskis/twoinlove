from anvil import *

from ._anvil_designer import DoRowTemplate
from ... import state


class DoRow(DoRowTemplate):
    """A plain row that leads to a page where you do something. item = {href, name, line, icon}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        state.set_attr(self.link, "href", self.item["href"])
        self.icon.classes.add("ic-" + self.item["icon"])
