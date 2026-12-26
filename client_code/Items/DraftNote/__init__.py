from anvil import *

from ._anvil_designer import DraftNoteTemplate
class DraftNote(DraftNoteTemplate):
    """What a phrase in the draft does to the listener. item = {quote, why, instead} (TW.draft.look)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.quote.text = "\"%s\"" % self.item["quote"]
