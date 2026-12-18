from anvil import *

from ._anvil_designer import KnotsTemplate
from ... import router, state, yb


def knot_item(k):
    return {"href": router.href("knot", k["id"]), "name": k["name"], "line": k["line"], "meta": k["area_name"],
            "icon": k["icon"], "tone": "urgent" if k.get("urgent") else ""}


def hit_item(h):
    page = {"knot": "knot", "tool": "tool", "lesson": "lesson"}[h["type"]]
    icon = {"knot": "knot", "tool": "sprout", "lesson": "book"}[h["type"]]
    return {"href": router.href(page, h["id"]), "name": h["name"], "line": h["line"], "meta": h["label"], "icon": icon}


class Knots(KnotsTemplate):
    """#knots, #knots/<area>, #knots/s/<words>: the knot library by area, and the plain-words lookup."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        args = list(args)
        area = str("")
        q = str("")
        if args and args[0] == "s":
            q = args[1] if len(args) > 1 else ""
        elif args:
            area = args[0]
        m = yb.meta()
        chips = [{"href": "#knots", "label": "All", "on": not area and not q}]
        chips += [{"href": router.href("knots", a["id"]), "label": a["name"], "icon": a["icon"], "on": a["id"] == area}
                  for a in m["areas"]]
        self.chips_panel.items = chips
        state.set_control_attr(self.search_box, "aria-label", "Describe what's going on")
        if q:
            self.search_box.text = q
            hits = yb.search(q)
            self.cards_panel.items = [hit_item(h) for h in hits]
            self.result_line.text = "%s for “%s”" % (state.plural(len(hits), "match", "matches"), q)
            self.empty.visible = not hits
            self.page_title = "Knots for " + q
        else:
            ks = yb.knots(area)
            self.cards_panel.items = [knot_item(k) for k in ks]
            self.result_line.text = ("%s in %s" % (state.plural(len(ks), "knot"), yb.area_name(area))) if area else \
                "%s across %d areas" % (state.plural(len(ks), "knot"), len(m["areas"]))
            self.empty.visible = not ks

    def _search(self):
        q = (self.search_box.text or "").strip()
        if len(q) < 2:
            state.toast("Type a word or two.", "error")
            return
        router.go("knots", "s", q)

    @handle("search_box", "pressed_enter")
    def search_box_pressed_enter(self, **event_args):
        self._search()

    @handle("search_button", "click")
    def search_button_click(self, **event_args):
        self._search()
