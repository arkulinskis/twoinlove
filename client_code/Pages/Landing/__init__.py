from anvil import *

from ._anvil_designer import LandingTemplate
from ... import router, state, yb

# The app's pitch video on the Addanapp YouTube channel (APP_MAKER/youtube/manifest.json), shown in the Watch section.
YT_VIDEO = "aim0oSRfd4M"
# The step-by-step how-to video (APP_MAKER/youtube/watch_both.py), the second frame in the Watch section.
YT_HOWTO = "ysH0Gcl2Wao"


class Landing(LandingTemplate):
    """#landing: the motto hero (BoxHero), the "what's going on?" lookup, the Watch section (pitch + how-to videos), the three moves, features, the Baloney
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
        self.dom_nodes["yt_cover"].addEventListener("click", self._play)
        self.dom_nodes["yt_cover_howto"].addEventListener("click", self._play_howto)

    def _frame(self, node, vid, title):
        """Swap a video's cover for YouTube's player (privacy-enhanced); nothing loads from YouTube before this click."""
        self.dom_nodes[node].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + vid + '?autoplay=1&rel=0&playsinline=1" '
            'title="' + title + '" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')

    def _play(self, event):
        self._frame("yt_frame", YT_VIDEO, "Twoinlove video")

    def _play_howto(self, event):
        self._frame("yt_frame_howto", YT_HOWTO, "Twoinlove how-to video")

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
