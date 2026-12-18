from anvil import *

from ._anvil_designer import CheckQTemplate
from ... import state


class CheckQ(CheckQTemplate):
    """One statement of a check-up. item = {n, q, scale, v (None or the chosen index)}. A choice is stored in
    item["v"] and raises x-answer on the panel."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.btns = [self.s0, self.s1, self.s2, self.s3, self.s4]
        scale = self.item.get("scale") or []
        self.box.classes["wide"] = len(scale) > 2
        for i, b in enumerate(self.btns):
            b.visible = i < len(scale)
            if i < len(scale):
                b.text = scale[i]
        state.set_attr(self.scale, "aria-label", "Your answer to statement %s" % self.item.get("n"))
        self._draw()

    def _draw(self):
        for i, b in enumerate(self.btns):
            on = self.item.get("v") == i
            b.role = ["cq-opt", "on"] if on else ["cq-opt"]
            if b.visible:
                state.set_control_attr(b, "aria-pressed", "true" if on else "false")
        self.box.classes["answered"] = self.item.get("v") is not None

    def _pick(self, k):
        self.item["v"] = k
        self._draw()
        self.parent.raise_event("x-answer", n=self.item.get("n"))

    @handle("s0", "click")
    def s0_click(self, **event_args):
        self._pick(0)

    @handle("s1", "click")
    def s1_click(self, **event_args):
        self._pick(1)

    @handle("s2", "click")
    def s2_click(self, **event_args):
        self._pick(2)

    @handle("s3", "click")
    def s3_click(self, **event_args):
        self._pick(3)

    @handle("s4", "click")
    def s4_click(self, **event_args):
        self._pick(4)
