from anvil import *

from ._anvil_designer import LiTemplate


class Li(LiTemplate):
    """One line of a heart-bulleted list. item = {text}."""

    def __init__(self, **properties):
        super().__init__(**properties)
