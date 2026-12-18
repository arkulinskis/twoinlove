from anvil import *

from ._anvil_designer import BaloneyTemplate
from ... import state, yb


class Baloney(BaloneyTemplate):
    """The Baloney button, on every piece of advice: "Baloney?" + how many people called it. Pressing it opens
    Dialogs.BaloneyDialog (reason + comment). Properties: kind (knot, tool, lesson, card, check, box, tip),
    ref (the advice's id) and title (shown to admins). The count loads quietly once the page is on screen."""

    def __init__(self, **properties):
        self._kind = ""
        self._ref = ""
        self._title = ""
        self._loaded_for = ""
        super().__init__(**properties)
        self.count_label.text = ""

    @property
    def kind(self):
        return self._kind

    @kind.setter
    def kind(self, value):
        self._kind = value or ""
        self._mine()

    @property
    def ref(self):
        return self._ref

    @ref.setter
    def ref(self, value):
        self._ref = value or ""
        self._mine()
        if getattr(self, "count_label", None) is not None and self._loaded_for:
            self._load()

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        self._title = value or ""

    def _key(self):
        return "%s/%s" % (self._kind, self._ref)

    def _mine(self):
        btn = getattr(self, "bal_button", None)
        if btn is None:
            return
        mine = self._key() in yb.baloney_mine()
        btn.text = "You said baloney" if mine else "Baloney?"
        btn.role = ["btn", "btn-sm", "bal-btn"] + (["said"] if mine else [])

    def _load(self):
        if not self._kind or not self._ref:
            return
        self._loaded_for = self._key()
        r = state.call_quiet("baloney_count", self._kind, self._ref)
        if isinstance(r, dict) and r.get("ok"):
            self._show_count(r["count"])

    def _show_count(self, n):
        self.count_label.text = "" if not n else ("1 person called baloney" if n == 1 else "%d people called baloney" % n)

    @handle("", "show")
    def form_show(self, **event_args):
        self._mine()
        if self._loaded_for != self._key():
            self._load()

    @handle("bal_button", "click")
    def bal_button_click(self, **event_args):
        from ...Dialogs.BaloneyDialog import BaloneyDialog
        n = alert(BaloneyDialog(kind=self._kind, ref=self._ref, title=self._title), buttons=[], role="app-dialog")
        if n is not None and n is not False:
            yb.baloney_add(self._key())
            self._mine()
            self._show_count(n)
            state.toast("Thanks. Baloney noted, and we read every one.", "ok")
