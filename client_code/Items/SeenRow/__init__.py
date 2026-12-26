from anvil import *

from ._anvil_designer import SeenRowTemplate
from ... import state

KINDS = {"note": "Note", "good": "Good list", "thanks": "Thank-you", "answer": "Answer"}


class SeenRow(SeenRowTemplate):
    """One thing that is shared right now. item = Couple.visible_from() + {mine}. Raises x-changed after Take back."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        self.kind.text = KINDS.get(i["kind"], "Note")
        self.title.text, self.title.visible = i.get("title") or "", bool(i.get("title"))
        self.day.text = ("Readable since " if i["kind"] != "answer" else "Question from ") + state.short_date(i["day"])
        self.back_button.visible = i["mine"]
        state.set_control_attr(self.back_button, "aria-label", "Take back: " + i["text"][:60])

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        i = self.item
        r = state.call("apart_withdraw", i["id"]) if i["kind"] == "answer" else state.call("note_share", i["id"], False, False)
        if r:
            state.toast("Taken back. It may have been read before.", "ok")
            self.parent.raise_event("x-changed")
