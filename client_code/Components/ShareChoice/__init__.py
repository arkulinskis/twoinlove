from anvil import *

from ._anvil_designer import ShareChoiceTemplate
from ... import state


class ShareChoice(ShareChoiceTemplate):
    """"Only me / My partner too" under every text that can be shared. Always starts at Only me.
    setup(linked, who) hides it for people who aren't linked; .shared is the choice."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.shared = False
        self.group.visible = False
        self._draw()

    def setup(self, linked, who):
        self.shared = False
        self.group.visible = bool(linked)
        self.both.text = "%s too" % (who or "My partner")
        self._draw()

    def _draw(self):
        for b, on in ((self.only_me, not self.shared), (self.both, self.shared)):
            b.role = ["seg", "on"] if on else ["seg"]
            state.set_control_attr(b, "aria-pressed", "true" if on else "false")

    @handle("only_me", "click")
    def only_me_click(self, **event_args):
        self.shared = False
        self._draw()

    @handle("both", "click")
    def both_click(self, **event_args):
        self.shared = True
        self._draw()
