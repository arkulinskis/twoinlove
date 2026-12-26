from anvil import *

from ._anvil_designer import NoteRowTemplate
from ... import state, twos


class NoteRow(NoteRowTemplate):
    """One line on the good list, a private note or a thank-you. item = {id, kind, text, day, shared, can_share, who, mine}.
    Only your own lines have buttons. Raises x-changed on the panel."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self._draw()

    def _draw(self):
        i = self.item
        mine, who = i.get("mine", True), i.get("who") or "your partner"
        self.text.text = i["text"]
        day = state.short_date(i["day"])
        self.box.classes["shared"] = bool(i.get("shared")) or not mine
        if not mine:
            self.by.text = "From %s, %s" % (who, day)
        elif i.get("shared"):
            self.by.text = "From you, %s. %s can read it." % (day, who)
        else:
            self.by.text = "From you, %s. Only you can see it." % day
        self.delete_button.visible = mine
        self.share_button.visible = mine and bool(i.get("shared") or i.get("can_share"))
        self.share_button.text = "Take back" if i.get("shared") else "Share"
        for b, word in ((self.delete_button, "Delete"), (self.share_button, self.share_button.text)):
            state.set_control_attr(b, "aria-label", "%s: %s" % (word, i["text"][:60]))

    @handle("share_button", "click")
    def share_button_click(self, **event_args):
        i = self.item
        on = not i.get("shared")
        if on and not twos.ask_share(i["text"], i.get("who") or "your partner"):
            return
        r = state.call("note_share", i["id"], on, on)
        if r:
            i.update(r["item"])
            state.toast("Shared." if on else "Taken back. It may have been read before.", "ok")
            self._draw()
            self.parent.raise_event("x-changed")

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        if confirm("\"%s\"" % self.item["text"][:200], title="Delete this for good?", buttons=[("Keep it", False), ("Delete", True)], role="app-dialog"):
            if state.call("note_delete", self.item["id"]):
                self.parent.raise_event("x-changed")
