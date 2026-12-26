from anvil import *

from ._anvil_designer import DeckRowTemplate
class DeckRow(DeckRowTemplate):
    """One printable card on screen. item = {set, q}."""

    def __init__(self, **properties):
        super().__init__(**properties)
