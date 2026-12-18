from anvil import *

from ._anvil_designer import BreathTemplate


class Breath(BreathTemplate):
    """A breathing pacer: a heart that grows on the in-breath and shrinks on the long out-breath (CSS only)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.on = False

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        self.on = not self.on
        self.box.classes["on"] = self.on
        self.go_button.text = "Stop" if self.on else "Start breathing"
        self.go_button.role = ["btn", "ic-pause"] if self.on else ["btn", "btn-primary", "ic-play"]
