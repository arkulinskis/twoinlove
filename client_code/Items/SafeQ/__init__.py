from anvil import *

from ._anvil_designer import SafeQTemplate
from ... import state


class SafeQ(SafeQTemplate):
    """One sign in the safety check. item = {q, v: "" | "yes" | "unsure"}. Tapping again clears it. Nothing leaves the page."""

    def __init__(self, **properties):
        super().__init__(**properties)
        state.set_attr(self.group, "aria-label", self.item["q"])
        self._draw()

    def _draw(self):
        for b, k in ((self.yes, "yes"), (self.unsure, "unsure")):
            on = self.item["v"] == k
            b.role = ["cq-opt", "on"] if on else ["cq-opt"]
            state.set_control_attr(b, "aria-pressed", "true" if on else "false")

    def _tap(self, k):
        self.item["v"] = "" if self.item["v"] == k else k
        self._draw()

    @handle("yes", "click")
    def yes_click(self, **event_args):
        self._tap("yes")

    @handle("unsure", "click")
    def unsure_click(self, **event_args):
        self._tap("unsure")
