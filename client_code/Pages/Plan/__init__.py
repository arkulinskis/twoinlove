from anvil import *
import anvil.server

from ._anvil_designer import PlanTemplate
from ... import router, state, yb

STARTERS = ["turn-toward", "weekly-check-in", "appreciation", "reunion-ritual"]


class Plan(PlanTemplate):
    """#plan: the member's grow plan (Growth.py): tools with this week's tick and the last 8 weeks, and the vine."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.plan_panel.add_event_handler("x-changed", self._changed)
        self._load()

    def _load(self):
        d = anvil.server.call("plan_list")
        cards = {t["id"]: t for t in yb.tool_cards([p["tool"] for p in d["items"]])}
        items: list = []
        for p in d["items"]:
            t = cards.get(p["tool"]) or {"name": p["tool"], "line": ""}
            items.append(dict(p, name=t["name"], line=t["line"]))
        self.items = items
        self.plan_panel.items = items
        self.empty.visible = not items
        if not items:
            self.suggest_panel.items = [{"href": router.href("tool", t["id"]), "name": t["name"], "line": t["line"],
                                         "meta": t["time"], "icon": t["icon"]} for t in yb.tool_cards(STARTERS)]
        self._vine()

    def _vine(self):
        ticks = 0
        for p in self.items:
            weeks: list = list(p.get("weeks") or [])
            ticks += len([w for w in weeks if w.get("on")])
        self.vine.level = min(11, ticks)
        this = len([p for p in self.items if p["this_week"]])
        self.week_line.text = ("This week: %d of %d done." % (this, len(self.items))) if self.items else ""

    def _changed(self, item=None, **event_args):
        if item is None:
            self._load()
            return
        self.items = [item if p["id"] == item["id"] else p for p in self.items]
        self._vine()
