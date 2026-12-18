from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import TimerTemplate


class Timer(TimerTemplate):
    """A countdown ring (YB.timer in yb-kit.js) for the time-out, the stress-reducing talk and check-ins.
    Properties: minutes, label (the line next to it). Built when shown, destroyed when hidden."""

    def __init__(self, **properties):
        self._minutes = 20
        self._label = ""
        self.engine = None
        super().__init__(**properties)
        self.caption.text = self._label

    @property
    def minutes(self):
        return self._minutes

    @minutes.setter
    def minutes(self, value):
        self._minutes = max(1, int(value or 20))

    @property
    def label(self):
        return self._label

    @label.setter
    def label(self, value):
        self._label = value or ""
        cap = getattr(self, "caption", None)
        if cap is not None:
            cap.text = self._label

    def _done(self):
        self.start_button.text = "Start"
        self.start_button.role = ["btn", "btn-primary", "ic-play"]
        self.done_label.text = "Time. Come back gently, and start with something kind."
        self.done_label.visible = True

    @handle("", "show")
    def form_show(self, **event_args):
        if self.engine is None:
            self.engine = window.YB.timer(self.dom_nodes["ring"], self._minutes * 60, anvil.js.report_exceptions(self._done))

    @handle("", "hide")
    def form_hide(self, **event_args):
        if self.engine is not None:
            self.engine.destroy()
            self.engine = None

    @handle("start_button", "click")
    def start_button_click(self, **event_args):
        if self.engine is None:
            return
        if self.engine.running():
            self.engine.pause()
            self.start_button.text = "Start"
            self.start_button.role = ["btn", "btn-primary", "ic-play"]
        else:
            self.done_label.visible = False
            self.engine.start()
            self.start_button.text = "Pause"
            self.start_button.role = ["btn", "ic-pause"]

    @handle("reset_button", "click")
    def reset_button_click(self, **event_args):
        if self.engine is not None:
            self.engine.reset()
        self.done_label.visible = False
        self.start_button.text = "Start"
        self.start_button.role = ["btn", "btn-primary", "ic-play"]
