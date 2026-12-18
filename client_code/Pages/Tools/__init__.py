from anvil import *

from ._anvil_designer import ToolsTemplate
from ... import router, state, yb

WHO = {"together": "together", "solo": "on your own", "either": "alone or together"}


class Tools(ToolsTemplate):
    """#tools, #tools/<category>: every tool, by kind."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        cat = list(args)[0] if args else ""
        m = yb.meta()
        chips = [{"href": "#tools", "label": "All", "on": not cat}]
        chips += [{"href": router.href("tools", c["id"]), "label": c["name"], "icon": c["icon"], "on": c["id"] == cat}
                  for c in m["cats"]]
        self.chips_panel.items = chips
        ts = yb.tools(cat)
        self.cards_panel.items = [{"href": router.href("tool", t["id"]), "name": t["name"], "line": t["line"],
                                   "meta": "%s · %s" % (t["time"], WHO.get(t["who"], "")), "icon": t["icon"]} for t in ts]
        self.result_line.text = state.plural(len(ts), "tool") + ((" in " + yb.cat_name(cat)) if cat else "")
