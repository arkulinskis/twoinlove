from anvil import *

from ._anvil_designer import ParaTemplate


class Para(ParaTemplate):
    """One paragraph of reading text. item = {text}."""

    def __init__(self, **properties):
        super().__init__(**properties)
