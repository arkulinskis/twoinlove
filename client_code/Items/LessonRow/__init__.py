from anvil import *

from ._anvil_designer import LessonRowTemplate
from ... import router, state


class LessonRow(LessonRowTemplate):
    """A lesson in a course list. item = {id, name, mins, done, score}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        state.set_attr(self.link, "href", router.href("lesson", i["id"]))
        self.link.classes["done"] = bool(i.get("done"))
        self.meta.text = ("Done, %d of 3 right" % i.get("score", 0)) if i.get("done") else "%d min" % i.get("mins", 3)
