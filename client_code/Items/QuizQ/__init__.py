from anvil import *

from ._anvil_designer import QuizQTemplate
from ... import state


class QuizQ(QuizQTemplate):
    """One quiz question. item = {q, options, answer, why, n}. Choosing an option locks it, shows right / not quite
    and the explanation, and raises x-answered(right=...) on the panel."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.btns = [self.o0, self.o1, self.o2, self.o3]
        opts = self.item.get("options") or []
        for i, b in enumerate(self.btns):
            b.visible = i < len(opts)
            if i < len(opts):
                b.text = opts[i]
        self.why.visible = False
        state.set_attr(self.opts, "aria-label", "Question %s" % self.item.get("n", ""))
        self.chosen = None

    def _pick(self, k):
        if self.chosen is not None:
            return
        self.chosen = k
        right = k == self.item.get("answer")
        for i, b in enumerate(self.btns):
            roles = ["quiz-opt"]
            if i == self.item.get("answer"):
                roles.append("right")
            elif i == k:
                roles.append("wrong")
            b.role = roles
            b.enabled = False
        self.why.text = ("Right. " if right else "Not quite. ") + (self.item.get("why") or "")
        self.why.role = ["quiz-why", "ok" if right else "no"]
        self.why.visible = True
        state.live(self.why)
        self.parent.raise_event("x-answered", right=right)

    @handle("o0", "click")
    def o0_click(self, **event_args):
        self._pick(0)

    @handle("o1", "click")
    def o1_click(self, **event_args):
        self._pick(1)

    @handle("o2", "click")
    def o2_click(self, **event_args):
        self._pick(2)

    @handle("o3", "click")
    def o3_click(self, **event_args):
        self._pick(3)
