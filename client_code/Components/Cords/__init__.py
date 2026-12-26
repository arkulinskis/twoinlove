from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import CordsTemplate
class Cords(CordsTemplate):
    """Two cords tied in a tangle that eases into a heart (tw-nd.js; the picture inside is the version without 3D).
    begin(loose, leaves, boxes) once the page knows its state; loose(0..1); pull("left" | "right"). Raises x-pull(side)
    when someone taps an end. Always give the same action as a button in the page."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self._opts, self._on = None, False
        self._tap = anvil.js.report_exceptions(self._tapped)

    def begin(self, loose=0, leaves=0, boxes=0):
        self._opts = {"loose": loose, "leaves": int(leaves), "boxes": int(boxes)}
        self._mount()

    def _mount(self):
        el = self.dom_nodes["stage"]
        if self._opts is not None and not self._on and el.isConnected:
            self._on = bool(window.TWN.mount(el, self._opts))

    @handle("", "show")
    def form_show(self, **event_args):
        self.dom_nodes["stage"].addEventListener("tw-pull", self._tap)
        self._mount()

    @handle("", "hide")
    def form_hide(self, **event_args):
        self.dom_nodes["stage"].removeEventListener("tw-pull", self._tap)
        self._on = False

    def _tapped(self, event):
        self.raise_event("x-pull", side=str(event.detail))

    def loose(self, value):
        self._opts = dict(self._opts or {}, loose=value)
        window.TWN.loose(self.dom_nodes["stage"], value)

    def pull(self, side):
        window.TWN.pull(self.dom_nodes["stage"], side)
