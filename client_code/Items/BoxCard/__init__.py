from anvil import *
import anvil.js

from ._anvil_designer import BoxCardTemplate
from ... import state


class BoxCard(BoxCardTemplate):
    """A box on the Box Room shelf. item = a box dict from BoxRoom.box_dict. Packed boxes can be edited or sealed;
    sealed ones can be opened on purpose (counted) or let go. Changes raise x-changed on the panel."""

    def __init__(self, **properties):
        super().__init__(**properties)
        b = self.item
        self.art.classes.add("c-" + b.get("color", "rose"))
        self.art.classes["sealed"] = bool(b.get("sealed"))
        self.card.classes["sealed"] = bool(b.get("sealed"))
        if b.get("sealed"):
            opened = b.get("opened", 0)
            self.status.text = "Sealed %s%s" % (state.short_date(b.get("sealed_at")),
                                                (", opened %s" % state.plural(opened, "time")) if opened else "")
        else:
            self.status.text = "Packed, not sealed yet"
        self.seal_button.visible = not b.get("sealed")
        self.edit_button.visible = not b.get("sealed")
        self.open_button.visible = bool(b.get("sealed"))

    @handle("seal_button", "click")
    def seal_button_click(self, **event_args):
        if not confirm("Sealing means it stays in the box. Its lid rule: %s." % self.item["lid_label"],
                       title="Seal “%s”?" % self.item["title"],
                       buttons=[("Not yet", False), ("Seal it", True)], role="app-dialog"):
            return
        r = state.call("box_seal", self.item["id"])
        if r:
            self.art.classes["closing"] = True
            state.toast("Sealed. It's in the box now.", "ok")
            anvil.js.window.setTimeout(lambda: self._changed(), 700)

    def _changed(self):
        if self.parent is not None:
            self.parent.raise_event("x-changed")

    @handle("edit_button", "click")
    def edit_button_click(self, **event_args):
        from ...Dialogs.BoxDialog import BoxDialog
        if alert(BoxDialog(box=self.item), buttons=[], role="app-dialog", large=True):
            self._changed()

    @handle("open_button", "click")
    def open_button_click(self, **event_args):
        from ...Dialogs.BoxOpen import BoxOpen
        if not confirm("Your lid rule says: %s. Open it anyway?" % self.item["lid_label"], title="Open on purpose?",
                       buttons=[("Leave it closed", False), ("Open it", True)], role="app-dialog"):
            return
        r = state.call("box_open", self.item["id"])
        if r:
            alert(BoxOpen(box=r["box"]), buttons=[], role="app-dialog", large=True)
            self._changed()

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        if not confirm("The box and everything in it is deleted for good. Nobody can bring it back.",
                       title="Let “%s” go?" % self.item["title"],
                       buttons=[("Keep it", False), ("Let it go", True)], role="app-dialog"):
            return
        if state.call("box_let_go", self.item["id"]):
            state.toast("Let go. Lighter already.", "ok")
            self._changed()
