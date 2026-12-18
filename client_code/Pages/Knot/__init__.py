from anvil import *

from ._anvil_designer import KnotTemplate
from ... import router, state, yb


def tool_item(t):
    return {"href": router.href("tool", t["id"]), "name": t["name"], "line": t["line"],
            "meta": "%s · %s" % (t["cat_name"], t["time"]), "icon": t["icon"]}


def lesson_item(le):
    return {"href": router.href("lesson", le["id"]), "name": le["name"], "line": le["course"],
            "meta": "%d min lesson" % le["mins"], "icon": "book"}


class Knot(KnotTemplate):
    """#knot/<id>: one knot: what it looks like, what's under it, myth vs truth, what helps, box + grow, tools,
    lessons, when to get help, sources, and the Baloney button."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        k = yb.knot(list(args)[0] if args else "")
        if not k:
            router.replace("knots")
            k = yb.knot(yb.knots()[0]["id"])
        self.page_title = k["name"]
        state.set_attr(self.back_link, "href", router.href("knots", k["area"]))
        self.back_text.text = k["area_name"]
        self.area.text = k["area_name"]
        self.title.text = k["name"]
        state.heading(self.title, 1)
        self.line.text = k["line"]
        self.urgent_box.visible = bool(k.get("urgent"))
        self.baloney.ref = k["id"]
        self.baloney.title = k["name"]
        self.signs_panel.items = [{"text": s} for s in k["signs"]]
        self.under.text = k["under"]
        self.myth.text, self.truth.text = k["myth"][0], k["myth"][1]
        self.steps_panel.items = [{"n": i + 1, "text": s} for i, s in enumerate(k["steps"])]
        self.box.text = k["box"]
        self.grow.text = k["grow"]
        self.tools_panel.items = [tool_item(t) for t in k["tool_cards"]]
        self.lessons_panel.items = [lesson_item(le) for le in k["lessons"]]
        self.lessons_sec.visible = bool(k["lessons"])
        self.pro.text = k["pro"]
        self.source.text = "Sources: " + k["source"]
        self.more_panel.items = [{"href": router.href("knot", o["id"]), "label": o["name"]} for o in k["same_area"]]
