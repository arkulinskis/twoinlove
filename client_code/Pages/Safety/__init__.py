from anvil import *
from anvil.js import window

from ._anvil_designer import SafetyTemplate
from ... import helplines, yb


class Safety(SafetyTemplate):
    """#safety: quick exit, emergency numbers, help lines by country (helplines.py), the signs, what a linked partner can
    see, why couples therapy isn't the first step. Opened from a link it adds nothing to the history (router.quiet).
    Plain and printable on purpose: no 3D, no offers, no server calls."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.lines_panel.items = helplines.LINES
        self.checked.text = "Every line was checked on its official page on %s. Numbers can change." % helplines.CHECKED
        signs = []
        for kid in ("controlling", "abuse"):
            k = yb.knot(kid)
            if k:
                signs += k["signs"][:4]
        self.signs_panel.items = [{"text": s} for s in signs]

    @handle("exit_button", "click")
    def exit_button_click(self, **event_args):
        window.YB.quickExit()
