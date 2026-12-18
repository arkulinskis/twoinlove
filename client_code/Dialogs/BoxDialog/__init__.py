from anvil import *
import anvil.server

from ._anvil_designer import BoxDialogTemplate
from ... import state

LIDS = ["together", "checkin", "counsellor", "forever"]
COLORS = ["rose", "plum", "lilac", "blush"]


class BoxDialog(BoxDialogTemplate):
    """Pack a new box, or edit a packed (not yet sealed) one. Closes with the saved box, or None."""

    def __init__(self, box=None, **properties):
        super().__init__(**properties)
        self.box_id = None
        self.lid = None
        self.color = "rose"
        if isinstance(box, dict):
            self.box_id = box.get("id")
            self.title_box.text = box.get("title", "")
            self.what_box.text = box.get("what", "")
            self.keep_box.text = box.get("keep", "")
            self.lid = box.get("lid")
            self.color = box.get("color", "rose")
            self.heading.text = "Edit the box"
            self.save_button.text = "Save the box"
        state.heading(self.heading, 2)
        state.set_control_attr(self.title_box, "aria-label", "Name it")
        state.set_control_attr(self.title_box, "maxlength", "80")
        state.set_control_attr(self.what_box, "maxlength", "3000")
        state.set_control_attr(self.keep_box, "maxlength", "1500")
        state.set_control_attr(self.what_box, "aria-label", "What goes in the box")
        state.set_control_attr(self.keep_box, "aria-label", "What we keep from it")
        self._draw()

    def _draw(self):
        for k, b in zip(LIDS, [self.l0, self.l1, self.l2, self.l3]):
            b.role = ["reason", "on"] if k == self.lid else ["reason"]
            state.set_control_attr(b, "aria-pressed", "true" if k == self.lid else "false")
        for k, b in zip(COLORS, [self.c0, self.c1, self.c2, self.c3]):
            b.role = ["swatch", "c-" + k] + (["on"] if k == self.color else [])
            state.set_control_attr(b, "aria-pressed", "true" if k == self.color else "false")

    def _set_lid(self, i):
        self.lid = LIDS[i]
        self._draw()

    def _set_color(self, i):
        self.color = COLORS[i]
        self._draw()

    @handle("l0", "click")
    def l0_click(self, **event_args):
        self._set_lid(0)

    @handle("l1", "click")
    def l1_click(self, **event_args):
        self._set_lid(1)

    @handle("l2", "click")
    def l2_click(self, **event_args):
        self._set_lid(2)

    @handle("l3", "click")
    def l3_click(self, **event_args):
        self._set_lid(3)

    @handle("c0", "click")
    def c0_click(self, **event_args):
        self._set_color(0)

    @handle("c1", "click")
    def c1_click(self, **event_args):
        self._set_color(1)

    @handle("c2", "click")
    def c2_click(self, **event_args):
        self._set_color(2)

    @handle("c3", "click")
    def c3_click(self, **event_args):
        self._set_color(3)

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        data = {"title": self.title_box.text or "", "what": self.what_box.text or "", "keep": self.keep_box.text or "",
                "lid": self.lid, "color": self.color}
        self.save_button.enabled = False
        try:
            r = anvil.server.call("box_save", data, self.box_id)
        finally:
            self.save_button.enabled = True
        if isinstance(r, dict) and r.get("ok"):
            self.raise_event("x-close-alert", value=r["box"])
        else:
            self.error.text = (r or {}).get("error") or "That didn't work."
            self.error.visible = True
