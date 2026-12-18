from anvil import *

from ._anvil_designer import BoxHeroTemplate


class BoxHero(BoxHeroTemplate):
    """The landing's one authored moment: three notes from the past drop into a heart box, the lid closes, and two
    vines grow out from behind it and twine into a heart. Pure SVG + CSS (app.css "hero"); the finished picture
    is the static state, so it shows even if animations are off."""

    def __init__(self, **properties):
        super().__init__(**properties)
