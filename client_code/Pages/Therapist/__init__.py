from anvil import *
from anvil.js import window

from ._anvil_designer import TherapistTemplate
from ... import state, twos

FIRST = ["You both say why you came. The therapist makes sure each of you gets time, so you don't have to win the floor.",
         "They ask about your history together, what works, and what the last fight looked like.",
         "Many also see each of you alone once, and should ask privately whether you feel safe at home.",
         "You agree on what you'd like to change, how often you meet, the price and how to stop.",
         "You may leave tired. Plan something easy for afterwards, and don't continue the session in the car."]


class Therapist(TherapistTemplate):
    """#therapist: how to choose, official registers, costs with source and date, questions to ask, the first session.
    No names of therapists and no paid places, on purpose. Update the figures in the template from their source pages."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.steps_panel.items = [{"n": i + 1, "text": s} for i, s in enumerate(FIRST)]

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        rows = twos.nodes(self.dom_nodes["asks"], "li")
        picked = [r for r in rows if r.querySelector("input").checked] or rows
        twos.copy("\n".join("- " + str(r.textContent).strip() for r in picked))

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.print()
