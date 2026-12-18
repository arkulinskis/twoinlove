from anvil import *
import anvil.server

from ._anvil_designer import BoxesTemplate
from ... import router, state

RULES = [
    "A box is for something that's over. If it's still happening, it's a knot to work on, not a box to close.",
    "Never box fear, threats or force. That's a safety matter: see the Safety page.",
    "Sealing isn't pretending it didn't happen. It means it was heard, and it stops being a weapon.",
    "Both of you can pack boxes. Neither of you packs one for the other.",
    "Opening a box on purpose is allowed. The lid rule says when and how, so it's a choice, not an ambush.",
    "Letting a box go is the last step, and only when you're both ready.",
]


class Boxes(BoxesTemplate):
    """#boxes, the Box Room: members pack, seal, open on purpose and let go of boxes (BoxRoom.py, private).
    Visitors see how it works and a sample shelf."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        me = state.me()
        self.member_part.visible = bool(me)
        self.guest_part.visible = not me
        self.pack_button.visible = bool(me)
        self.signup_link.visible = not me
        self.rules_panel.items = [{"text": r} for r in RULES]
        self.boxes_panel.add_event_handler("x-changed", self._load)
        if me:
            self._load()

    def _load(self, **event_args):
        d = anvil.server.call("boxes_list")
        self.boxes_panel.items = d["boxes"]
        self.empty.visible = not d["boxes"]
        self.count.text = "%d sealed · %d packed" % (d["sealed"], d["packed"])

    @handle("pack_button", "click")
    def pack_button_click(self, **event_args):
        from ...Dialogs.BoxDialog import BoxDialog
        if alert(BoxDialog(), buttons=[], role="app-dialog", large=True):
            state.toast("Packed. Seal it when you're ready.", "ok")
            self._load()

    @handle("example_button", "click")
    def example_button_click(self, **event_args):
        if state.call("box_example"):
            self._load()
