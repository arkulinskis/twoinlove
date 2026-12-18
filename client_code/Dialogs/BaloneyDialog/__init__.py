from anvil import *
import anvil.server

from ._anvil_designer import BaloneyDialogTemplate
from ... import state

REASONS = ["doesnt-fit", "too-simple", "wrong", "assumes", "worse", "other"]


class BaloneyDialog(BaloneyDialogTemplate):
    """Pick why a piece of advice is baloney and (optionally) say more. Closes with the new count, or None."""

    def __init__(self, kind, ref, title, **properties):
        super().__init__(**properties)
        self.kind, self.ref, self.advice = kind, ref, title
        self.about.text = "On “%s”. Honest pushback makes the advice better." % (title or "this advice")
        self.reason = None
        self.btns = [self.r0, self.r1, self.r2, self.r3, self.r4, self.r5]
        state.set_control_attr(self.comment_box, "aria-label", "Your comment")
        self._draw()

    def _draw(self):
        for k, b in zip(REASONS, self.btns):
            on = k == self.reason
            b.role = ["reason", "on"] if on else ["reason"]
            state.set_control_attr(b, "aria-pressed", "true" if on else "false")

    def _pick(self, i):
        self.reason = REASONS[i]
        self.error.visible = False
        self._draw()

    @handle("r0", "click")
    def r0_click(self, **event_args):
        self._pick(0)

    @handle("r1", "click")
    def r1_click(self, **event_args):
        self._pick(1)

    @handle("r2", "click")
    def r2_click(self, **event_args):
        self._pick(2)

    @handle("r3", "click")
    def r3_click(self, **event_args):
        self._pick(3)

    @handle("r4", "click")
    def r4_click(self, **event_args):
        self._pick(4)

    @handle("r5", "click")
    def r5_click(self, **event_args):
        self._pick(5)

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        if self.reason is None:
            self.error.text = "Pick one of the reasons above."
            self.error.visible = True
            return
        self.send_button.enabled = False
        try:
            r = anvil.server.call("baloney_send", self.kind, self.ref, self.advice, self.reason,
                                  self.comment_box.text or "")
        finally:
            self.send_button.enabled = True
        if isinstance(r, dict) and r.get("ok"):
            self.raise_event("x-close-alert", value=r["count"])
        else:
            self.error.text = (r or {}).get("error") or "That didn't work."
            self.error.visible = True
