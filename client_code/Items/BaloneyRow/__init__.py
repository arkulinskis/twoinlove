from anvil import *

from ._anvil_designer import BaloneyRowTemplate
from ... import state

PAGES = {"knot": "knot", "tool": "tool", "lesson": "lesson", "check": "check", "box": "boxes", "tip": "home"}


class BaloneyRow(BaloneyRowTemplate):
    """Admin -> Baloney: one comment on a piece of advice. Status buttons and Delete raise x-changed."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        self.when.text = state.short_date(i.get("when")) + (" · demo" if i.get("demo") else "")
        if i["kind"] == "card":
            href = "#cards/" + i["ref"].split(":")[0]
        else:
            page = PAGES.get(i["kind"], "home")
            href = "#" + page + ("/" + i["ref"] if page not in ("boxes", "home") else "")
        state.set_attr(self.link, "href", href)
        self.comment.visible = bool(i.get("comment"))
        for status, btn in (("new", self.new_button), ("heard", self.heard_button), ("fixed", self.fixed_button)):
            btn.role = ["btn", "btn-sm", "btn-primary"] if i.get("status") == status else ["btn", "btn-sm"]

    def _status(self, status):
        if state.call("admin_baloney_set", self.item["id"], status, self.note_box.text or ""):
            state.toast("Saved", "ok")
            self.parent.raise_event("x-changed")

    @handle("new_button", "click")
    def new_button_click(self, **event_args):
        self._status("new")

    @handle("heard_button", "click")
    def heard_button_click(self, **event_args):
        self._status("heard")

    @handle("fixed_button", "click")
    def fixed_button_click(self, **event_args):
        self._status("fixed")

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        if confirm("Delete this comment?", buttons=[("Cancel", False), ("Delete", True)], role="app-dialog"):
            if state.call("admin_baloney_delete", self.item["id"]) is not None:
                self.parent.raise_event("x-changed")
