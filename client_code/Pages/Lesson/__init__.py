from anvil import *

from ._anvil_designer import LessonTemplate
from ... import router, state, yb


class Lesson(LessonTemplate):
    """#lesson/<id>: read, the takeaway, three questions (the lesson counts as done once all three are answered),
    a tool to try, previous / next."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        le = yb.lesson(list(args)[0] if args else "")
        if not le:
            router.replace("learn")
            le = yb.lesson(yb.all_lessons()[0]["id"])
        self.le = le
        self.page_title = le["name"]
        self.crumb.text = le["course"]["name"]
        self.meta.text = "Lesson %d of %d · %d min" % (le["number"], le["of"], le["mins"])
        self.title.text = le["name"]
        state.heading(self.title, 1)
        self.baloney.ref = le["id"]
        self.baloney.title = le["name"]
        self.read_panel.items = [{"text": p} for p in le["read"]]
        self.key.text = le["key"]
        self.quiz_panel.items = [dict(q, n=i + 1) for i, q in enumerate(le["quiz"])]
        self.quiz_panel.add_event_handler("x-answered", self._answered)
        self.answers = []
        tc = le.get("try_card")
        self.try_panel.items = [{"href": router.href("tool", tc["id"]), "name": tc["name"], "line": tc["line"],
                                 "meta": "%s · %s" % (tc["cat_name"], tc["time"]), "icon": tc["icon"]}] if tc else []
        self.source.text = "Sources: " + le["source"]
        self.prev_link.visible = bool(le.get("prev"))
        if le.get("prev"):
            state.set_attr(self.prev_link, "href", router.href("lesson", le["prev"]["id"]))
            self.prev_text.text = "Previous"
        if le.get("next"):
            state.set_attr(self.next_link, "href", router.href("lesson", le["next"]["id"]))
            self.next_text.text = "Next: " + le["next"]["name"]
        else:
            state.set_attr(self.next_link, "href", "#learn")
            self.next_text.text = "All courses"
        if le["id"] in yb.progress():
            self.result.text = "You've done this lesson (%d of 3 right). Answer again any time." % yb.progress()[le["id"]]
            self.result.visible = True

    def _answered(self, right=False, **event_args):
        self.answers.append(bool(right))
        if len(self.answers) < len(self.le["quiz"]):
            return
        score = len([a for a in self.answers if a])
        if yb.mark_done(self.le["id"], score):
            msg = {3: "Three out of three. Lesson done!", 2: "Two out of three. Lesson done."}.get(
                score, "%d out of 3. Lesson done: the explanations are the useful part." % score)
            self.result.text = msg + ("" if state.me() else " Sign up to keep your progress on every device.")
            self.result.visible = True
            state.toast("Lesson done", "ok")
