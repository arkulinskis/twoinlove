from anvil import *

from ._anvil_designer import BoxOpenTemplate
from ... import state


class BoxOpen(BoxOpenTemplate):
    """A sealed box, opened on purpose: what's inside and what was kept from it."""

    def __init__(self, box, **properties):
        super().__init__(**properties)
        self.heading.text = box["title"]
        state.heading(self.heading, 2)
        self.meta.text = "Sealed %s · opened %s · lid rule: %s" % (
            state.short_date(box.get("sealed_at")), state.plural(box.get("opened", 0), "time"), box.get("lid_label", ""))
        self.what.text = box.get("what", "")
        self.keep.text = box.get("keep", "")
        self.keep_part.visible = bool(box.get("keep"))

    @handle("close_button", "click")
    def close_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=True)
