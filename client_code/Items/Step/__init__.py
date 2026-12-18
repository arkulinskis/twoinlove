from anvil import *

from ._anvil_designer import StepTemplate


class Step(StepTemplate):
    """One numbered step. item = {n, text}."""

    def __init__(self, **properties):
        super().__init__(**properties)
