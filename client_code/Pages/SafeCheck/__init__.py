from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import SafeCheckTemplate
from ... import helplines, router, state, yb

PICK = "Choose a country"


class SafeCheck(SafeCheckTemplate):
    """"Is this safe for you?" Opened by router.quiet(): the address and the tab's title don't change, nothing is added to
    the history, NOTHING is sent to the server (not even that it was opened) and nothing is stored. While it is open,
    <html> carries .tl-quiet, which also stops session_guard's error reports. Don't add server calls, state.store_set,
    the Baloney button or links to couple tools here. The result never says that someone is safe."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.intro.text = yb.check("safety")["intro"]
        state.heading(self.headline, 2)
        self.country.items = [PICK] + helplines.countries()
        state.set_control_attr(self.country, "autocomplete", "off")
        self.checked.text = "Every line was checked on its official page on %s. Numbers can change." % helplines.CHECKED
        self._leaving = anvil.js.report_exceptions(self._forget)
        self._forget()

    def _forget(self, event=None):
        self.signs = [{"q": i["q"], "v": ""} for i in yb.check("safety")["items"]]
        self.q_panel.items = self.signs
        self.country.selected_value = PICK
        self._lines()
        self._show(False)

    def _show(self, result):
        self.ask_part.visible = not result
        self.result_part.visible = result

    @handle("", "show")
    def form_show(self, **event_args):
        window.TW.quiet(True)
        window.addEventListener("pagehide", self._leaving)

    @handle("", "hide")
    def form_hide(self, **event_args):
        window.removeEventListener("pagehide", self._leaving)
        window.TW.quiet(False)
        for s in self.signs:
            s["v"] = ""

    @handle("done_button", "click")
    def done_button_click(self, **event_args):
        yes = [s for s in self.signs if s["v"] == "yes"]
        unsure = [s for s in self.signs if s["v"] == "unsure"]
        if yes:
            self.headline.text = "What you marked is a good reason to talk to someone who knows about this"
            self.summary.text = ("These are ways people frighten or control a partner. That isn't a knot the two of you can untangle, and it isn't "
                                 "your fault. You don't have to decide anything today. A trained person can listen, help you think about "
                                 "safety, and go at your speed.")
        elif unsure:
            self.headline.text = "Not being sure is reason enough to ask"
            self.summary.text = ("Many people who call a help line start with \"I don't know if this counts\". You can describe one moment and "
                                 "ask what they make of it. Nobody will push you to do anything.")
        else:
            self.headline.text = "You didn't mark any of these signs"
            self.summary.text = ("That is all this page can tell you. It can't tell you that you're safe: the list is short, and you know things it "
                                 "doesn't. If something still feels wrong, that's reason enough to talk to someone.")
        self.neck_box.visible = any("neck" in s["q"] and s["v"] for s in self.signs)
        self._show(True)
        window.scrollTo(0, 0)
        state.set_attr(self.headline, "tabindex", "-1")  # the keyboard and screen readers go on at the answer
        anvil.js.get_dom_node(self.headline).focus()

    @handle("country", "change")
    def country_change(self, **event_args):
        self._lines()

    def _lines(self):
        c = self.country.selected_value
        chosen = c != PICK
        self.lines_panel.items = helplines.for_country(c) if chosen else helplines.LINES
        self.emergency.text = "In an emergency: %s." % helplines.EMERGENCY[c] if chosen else ""
        self.emergency.visible = chosen

    @handle("again_button", "click")
    def again_button_click(self, **event_args):
        self._show(False)
        window.scrollTo(0, 0)

    @handle("clear_button", "click")
    def clear_button_click(self, **event_args):
        self._forget()
        window.scrollTo(0, 0)

    @handle("exit_button", "click")
    def exit_button_click(self, **event_args):
        window.YB.quickExit()

    def back_click(self, event):
        router.show()
