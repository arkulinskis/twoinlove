from anvil import *

from ._anvil_designer import CourseBlockTemplate
from ... import state


class CourseBlock(CourseBlockTemplate):
    """One course on #learn. item = {n, id, name, line, lessons: [{id, name, mins, done, score}]}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        ls = self.item["lessons"]
        done = len([x for x in ls if x.get("done")])
        self.count.text = "%d of %d" % (done, len(ls))
        self.lessons_panel.items = ls
        state.heading(self.name, 2)
