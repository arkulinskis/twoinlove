from anvil import *
from anvil.js import window

from ._anvil_designer import PauseTemplate
from ... import state, twos, yb

SAY = ["{partner}, this is getting too much for me. I want to stop now and come back at {time}. Is that all right?",
       "I'm too wound up to listen well. Can we take a break and try again at {time}?",
       "I'm not leaving this. I'm leaving it alone until {time}, and then I'd like to hear you. Does that work?"]
BACK = ["Thank you for giving me that time. I'd like to understand what it was like for you.",
        "My part was that I got loud. Can we start again, slower?",
        "Before we go on: I'm on your side, even when I sound like I'm not."]


class Pause(PauseTemplate):
    """#pause: a break from an argument. Kept in this tab only (TW.pause, sessionStorage). It can't message, call or track
    the other person, on purpose. #pause works without an account."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.minutes, self.fixed, self.n, self.tick = 20, 0, 0, None
        self.words_panel.items = [{"text": s} for s in BACK]
        until = str(window.TW.pause.get() or "")
        self.until = float(until) if until else 0
        self.dom_nodes["until"].addEventListener("input", self._typed)
        self._pick(20)
        self._go("on" if self.until else "set")

    def _go(self, part):
        self.set_part.visible, self.on_part.visible, self.back_part.visible = part == "set", part == "on", part == "back"
        self._stop()
        if part == "on":
            self._draw()
            self.tick = window.setInterval(self._draw, 1000)

    def _stop(self):
        if self.tick is not None:
            window.clearInterval(self.tick)
            self.tick = None

    @handle("", "hide")
    def form_hide(self, **event_args):
        self._stop()

    def _end(self):
        return self.fixed or window.Date.now() + self.minutes * 60000

    def _pick(self, minutes, fixed=0):
        self.minutes, self.fixed = minutes, fixed
        for b, m in ((self.m20, 20), (self.m45, 45), (self.m90, 90)):
            on = not fixed and m == minutes
            b.role = ["tw-choice", "on"] if on else ["tw-choice"]
            state.set_control_attr(b, "aria-pressed", "true" if on else "false")
        if not fixed:
            self.dom_nodes["until"].value = ""
        self._say()

    def _say(self):
        s = SAY[self.n % len(SAY)].replace("{time}", str(window.TW.pause.clock(self._end())))
        name = yb.partner()
        s = s.replace("{partner}, ", name + ", ") if name else s.replace("{partner}, this", "This")
        self.dom_nodes["say"].textContent = s

    def _typed(self, event):
        v = str(self.dom_nodes["until"].value or "")
        if v:
            self._pick(0, window.TW.pause.at(v))

    @handle("m20", "click")
    def m20_click(self, **event_args):
        self._pick(20)

    @handle("m45", "click")
    def m45_click(self, **event_args):
        self._pick(45)

    @handle("m90", "click")
    def m90_click(self, **event_args):
        self._pick(90)

    def other_words(self, event):
        self.n += 1
        self._say()

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        twos.copy(str(self.dom_nodes["say"].textContent))

    @handle("start_button", "click")
    def start_button_click(self, **event_args):
        self.until = self._end()
        window.TW.pause.set(self.until)
        self._go("on")
        window.scrollTo(0, 0)

    def _draw(self):
        left = (self.until - window.Date.now()) / 1000
        self.dom_nodes["clock"].textContent = window.TW.pause.clock(self.until)
        m = int(left // 60) + 1
        text = ("About %s to go." % state.plural(m, "minute") if m < 90 else "About %s to go." % state.plural(int(round(m / 60.0)), "hour")) if left > 0 else \
            "It's time. Not ready? Take longer and say so."
        if str(self.dom_nodes["left"].textContent) != text:
            self.dom_nodes["left"].textContent = text

    @handle("more_button", "click")
    def more_button_click(self, **event_args):
        self.until = max(self.until, window.Date.now()) + 20 * 60000
        window.TW.pause.set(self.until)
        self._draw()
        state.toast("Tell your partner the new time too.", "ok")

    @handle("ics_button", "click")
    def ics_button_click(self, **event_args):
        twos.ics(at=self.until, minutes=15, title="Reminder", file="reminder.ics", alarm=True)

    @handle("ready_button", "click")
    def ready_button_click(self, **event_args):
        window.TW.pause.set(0)
        self.until = 0
        self._go("back")
        window.scrollTo(0, 0)

    @handle("stop_button", "click")
    def stop_button_click(self, **event_args):
        window.TW.pause.set(0)
        self.until = 0
        self._pick(20)
        self._go("set")

    @handle("new_button", "click")
    def new_button_click(self, **event_args):
        self.stop_button_click()
