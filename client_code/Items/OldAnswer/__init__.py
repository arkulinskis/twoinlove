from anvil import *

from ._anvil_designer import OldAnswerTemplate
from ... import state


class OldAnswer(OldAnswerTemplate):
    """An answer of mine from a link that has ended. Only I can see it. item = {id, question, text, day}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.by.text = "Yours, %s. Only you can see it now." % state.short_date(self.item["day"])

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        if state.call("apart_old_delete", self.item["id"]):
            self.parent.raise_event("x-changed")
