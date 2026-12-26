from anvil import *
import anvil.server

from ._anvil_designer import GoodTemplate
from ... import state, twos


class Good(GoodTemplate):
    """#good: the good list. Your lines are private until you share them; a linked partner adds and removes their own."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.n = 0
        self.panel.add_event_handler("x-changed", self._load)
        self._load()

    def _load(self, **event_args):
        d = anvil.server.call("good_list")
        self.partner = d["partner"] or "Your partner"
        self.who.setup(d["linked"], self.partner)
        self.alone_note.visible = not d["linked"]
        self.items = [dict(i, who=self.partner) for i in d["items"]]
        self.panel.items = self.items
        self.empty.visible = not self.items
        self.hard_part.visible = bool(self.items)
        self.count_line.text = state.plural(len(self.items), "good thing") if self.items else ""
        self._one()

    def _one(self):
        if self.items:
            i = self.items[self.n % len(self.items)]
            self.one_text.text = i["text"]
            self.one_by.text = "%s, %s" % ("You wrote this" if i["mine"] else self.partner + " wrote this", state.short_date(i["day"]))
            self.another_button.visible = len(self.items) > 1

    @handle("another_button", "click")
    def another_button_click(self, **event_args):
        self.n += 1
        self._one()

    def hint_click(self, event):
        self.text_box.text = str(event.currentTarget.textContent).replace("...", " ")
        self.text_box.focus()

    @handle("add_button", "click")
    def add_button_click(self, **event_args):
        if len((self.text_box.text or "").strip()) < 2:
            state.toast("Write a few words first.", "error")
            return
        if twos.add("good", self.text_box.text, self.who.shared, self.partner):
            self.text_box.text = ""
            self._load()
