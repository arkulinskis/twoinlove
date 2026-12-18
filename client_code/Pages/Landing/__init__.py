from anvil import *

from ._anvil_designer import LandingTemplate
from ... import router, state, yb


class Landing(LandingTemplate):
    """#landing: the motto hero (BoxHero), the "what's going on?" lookup, the three moves, features, the Baloney
    button, FAQ. Static copy lives in the template."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        me = state.me()
        self.guest_cta.visible = not me
        self.member_cta.visible = bool(me)
        if me:
            state.set_attr(self.band_link, "href", "#home")
        state.set_control_attr(self.q_box, "aria-label", "What's going on between you?")
        m = yb.meta()
        self.counts.text = "%d knots · %d tools · %d lessons · %d talk cards · %d check-ups" % (
            m["knots"], m["tools"], m["lessons"], m["cards"], m["checks"])

    def _go(self):
        q = (self.q_box.text or "").strip()
        if len(q) < 2:
            router.go("knots")
        else:
            router.go("knots", "s", q)

    @handle("q_box", "pressed_enter")
    def q_box_pressed_enter(self, **event_args):
        self._go()

    @handle("q_button", "click")
    def q_button_click(self, **event_args):
        self._go()
