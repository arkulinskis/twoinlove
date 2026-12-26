from anvil import *

from ._anvil_designer import ChecksTemplate
from ... import router, yb

ICONS = {"checkup": "pulse", "horsemen": "bolt", "attachment": "users", "conflict": "chat", "feel-loved": "heart",
         "ready-box": "box", "safety": "shield"}


class Checks(ChecksTemplate):
    """#checks: the list of check-ups."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.cards_panel.items = [{"href": router.href("check", c["id"]), "name": c["name"], "line": c["line"],
                                   "meta": "%s · %d statements" % (c["time"], c["n"]) if c["id"] != "safety" else "Never saved, never sent", "icon": ICONS.get(c["id"], "pulse"),
                                   "tone": "urgent" if c["id"] == "safety" else ""} for c in yb.checks()]
