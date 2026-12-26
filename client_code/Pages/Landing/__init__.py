from anvil import *
from anvil.js import window

from ._anvil_designer import LandingTemplate
from ... import router, state, twos, yb

# The app's pitch video on the Addanapp YouTube channel (APP_MAKER/youtube/manifest.json), shown in the Watch section.
YT_VIDEO = "aim0oSRfd4M"
# The step-by-step how-to video (APP_MAKER/youtube/watch_both.py), the second frame in the Watch section.
YT_HOWTO = "ysH0Gcl2Wao"


NOW = [("pause", "Pause this argument", "A break with a time to come back.", "pause"),
       ("draft", "Repair drafts", "Put a hurt sentence in calmer words, your own.", "edit"),
       ("evening", "Ten-minute evening", "Four small parts, on days you choose.", "clock")]
TWO = [("apart", "Answer apart, open together", "The same question, two sealed answers. Both open when both are in.", "mail"),
       ("good", "Our good list", "Small good things, written down for a hard week.", "heart"),
       ("shared", "What your partner can see", "The complete list, on one page.", "lock")]


class Landing(LandingTemplate):
    """#landing: the motto beside the cords (pick a knot, pull either end: each pull shows a real step from that knot and loosens
    the tangle), the "what's going on?" lookup, the three moves, things to do now and with two, privacy, FAQ, the videos. Static copy lives in the template."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        me = state.me()
        self.guest_cta.visible = not me
        self.member_cta.visible = bool(me)
        if me:
            state.set_attr(self.band_link, "href", "#home")
        state.set_control_attr(self.q_box, "aria-label", "What's going on between you?")
        self.cords.begin(0)
        self.cords.add_event_handler("x-pull", lambda side, **e: self._pull(side))
        row = lambda x: {"href": "#" + x[0], "name": x[1], "line": x[2], "icon": x[3]}
        self.now_panel.items = [row(x) for x in NOW]
        self.two_panel.items = [row(x) for x in TWO]
        m = yb.meta()
        self.counts.text = "%d knots · %d tools · %d lessons · %d talk cards · %d check-ups" % (
            m["knots"], m["tools"], m["lessons"], m["cards"], m["checks"])
        self.dom_nodes["yt_cover"].addEventListener("click", self._play)
        self.dom_nodes["yt_cover_howto"].addEventListener("click", self._play_howto)

    # ---- the cords: every pull is one of the knot's own steps
    def _pick(self, knot_id):
        k = yb.knot(knot_id)
        self.steps, self.at, self.knot_name = k["steps"][:4], 0, k["name"]
        for b in twos.nodes(window.document, ".tw-picks button"):
            b.setAttribute("aria-pressed", "true" if str(b.getAttribute("data-knot")) == knot_id else "false")
        self.dom_nodes["step"].textContent = "Pull an end, gently. Each pull is one small step."
        state.set_attr(self.knot_link, "href", router.href("knot", knot_id))
        self.cords.loose(0)

    def pick_click(self, event):
        self._pick(str(event.currentTarget.getAttribute("data-knot")))

    def _pull(self, side):
        n = len(self.steps)
        if self.at < n:
            self.dom_nodes["step"].textContent = "%d of %d. %s" % (self.at + 1, n, self.steps[self.at])
            self.at += 1
        else:
            self.dom_nodes["step"].textContent = "Loose, for now. A real one takes longer than four pulls, and you can stop whenever you like."
        self.cords.loose(self.at / float(n))
        self.cords.pull(side)

    def pull_left(self, event):
        self._pull("left")

    def pull_right(self, event):
        self._pull("right")

    @handle("", "show")
    def form_show(self, **event_args):
        self._pick("same-fight")  # the buttons exist in the page only now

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
