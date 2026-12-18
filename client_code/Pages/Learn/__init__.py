from anvil import *

from ._anvil_designer import LearnTemplate
from ... import state, yb


class Learn(LearnTemplate):
    """#learn: the six courses with their lessons ticked off (account progress for members, this browser's for guests)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        done = yb.progress()
        blocks = []
        for i, co in enumerate(yb.courses()):
            ls = [dict(le, done=le["id"] in done, score=done.get(le["id"], 0)) for le in co["lessons"]]
            blocks.append({"n": i + 1, "id": co["id"], "name": co["name"], "line": co["line"], "lessons": ls})
        self.courses_panel.items = blocks
        total = len(yb.all_lessons())
        n = len([k for k in done])
        self.progress.text = "%d of %d lessons done" % (n, total)
        self.fill.style["width"] = "%d%%" % (100 * n // max(1, total))
        state.set_attr(self.track, "aria-label", "%d of %d lessons done" % (n, total))
        self.guest_note.visible = not state.me()
