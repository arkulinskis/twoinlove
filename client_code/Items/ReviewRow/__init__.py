from anvil import *

from ._anvil_designer import ReviewRowTemplate
class ReviewRow(ReviewRowTemplate):
    """Admin: one review. item = Reviews._dict + {label}. Raises x-open."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        self.name.text = i["label"]
        self.line.text = "%s, %s. %s" % (i["name"] or "No name yet", i["reviewed_on"] or "no date", "Shown on its page" if i["published"] else "Not shown")

    @handle("open_button", "click")
    def open_button_click(self, **event_args):
        self.parent.raise_event("x-open", ref=self.item["ref"])
