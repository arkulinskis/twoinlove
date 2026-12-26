from anvil import *

from ._anvil_designer import PartRowTemplate
class PartRow(PartRowTemplate):
    """One part of an evening. item = {mins, name, text}."""

    def __init__(self, **properties):
        super().__init__(**properties)
