from anvil import *
from anvil.js import window

from ._anvil_designer import SafetyTemplate
from ... import yb

LINES = [
    {"where": "United States", "name": "National Domestic Violence Hotline", "how": "1-800-799-7233",
     "href": "tel:18007997233", "note": "24/7. Or text START to 88788, or chat at thehotline.org."},
    {"where": "Canada", "name": "ShelterSafe: find a shelter or line near you", "how": "sheltersafe.ca",
     "href": "https://www.sheltersafe.ca", "note": "Maps every province's services."},
    {"where": "Québec", "name": "SOS violence conjugale", "how": "1-800-363-9010", "href": "tel:18003639010",
     "note": "24/7, free, in French and English."},
    {"where": "United Kingdom", "name": "National Domestic Abuse Helpline (Refuge)", "how": "0808 2000 247",
     "href": "tel:08082000247", "note": "24/7, free."},
    {"where": "United Kingdom", "name": "Men's Advice Line (Respect)", "how": "0808 801 0327", "href": "tel:08088010327",
     "note": "For men experiencing abuse."},
    {"where": "United Kingdom", "name": "Galop, LGBT+ domestic abuse helpline", "how": "0800 999 5428",
     "href": "tel:08009995428", "note": ""},
    {"where": "Australia", "name": "1800RESPECT", "how": "1800 737 732", "href": "tel:1800737732", "note": "24/7."},
    {"where": "France", "name": "Violences Femmes Info", "how": "3919", "href": "tel:3919", "note": "24/7, free."},
    {"where": "Latvia", "name": "Victim support helpline", "how": "116006", "href": "tel:116006", "note": ""},
    {"where": "Anywhere", "name": "Find a Helpline: free lines in 130+ countries", "how": "findahelpline.com",
     "href": "https://findahelpline.com", "note": ""},
]


class Safety(SafetyTemplate):
    """#safety: quick exit, emergency numbers, help lines by country, the signs (from the controlling + abuse knots),
    why couples therapy isn't the first step, and leaving no trace."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.lines_panel.items = LINES
        signs = []
        for kid in ("controlling", "abuse"):
            k = yb.knot(kid)
            if k:
                signs += k["signs"][:4]
        self.signs_panel.items = [{"text": s} for s in signs]

    @handle("exit_button", "click")
    def exit_button_click(self, **event_args):
        window.YB.quickExit()
