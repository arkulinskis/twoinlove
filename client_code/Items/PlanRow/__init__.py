from anvil import *

from ._anvil_designer import PlanRowTemplate
from ... import router, state


class PlanRow(PlanRowTemplate):
    """One tool in the grow plan with the last 8 weeks as hearts. item = plan dict + {name, line}.
    Ticking this week / removing raises x-changed(item=...) on the panel."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self._draw()

    def _draw(self):
        i = self.item
        state.set_attr(self.link, "href", router.href("tool", i["tool"]))
        for el, w in zip([self.w0, self.w1, self.w2, self.w3, self.w4, self.w5, self.w6, self.w7], i.get("weeks") or []):
            el.classes["on"] = bool(w["on"])
        done = len([w for w in (i.get("weeks") or []) if w["on"]])
        state.set_attr(self.weeks, "aria-label", "Done in %d of the last 8 weeks" % done)
        s = i.get("streak", 0)
        self.streak.text = ("%s in a row" % state.plural(s, "week")) if s > 1 else (
            "Done this week" if i.get("this_week") else "Not yet this week")
        self.tick_button.text = "Done this week" if i.get("this_week") else "We did it this week"
        self.tick_button.role = ["btn", "btn-sm", "ic-check"] + (["btn-primary"] if i.get("this_week") else [])
        state.set_control_attr(self.tick_button, "aria-pressed", "true" if i.get("this_week") else "false")
        self.card.classes["done"] = bool(i.get("this_week"))

    @handle("tick_button", "click")
    def tick_button_click(self, **event_args):
        r = state.call("plan_tick", self.item["id"], not self.item.get("this_week"))
        if r:
            name, line = self.item["name"], self.item["line"]
            self.item = dict(r["item"], name=name, line=line)
            self._draw()
            if self.item.get("this_week"):
                state.toast("Ticked. A heart for this week.", "ok")
            self.parent.raise_event("x-changed", item=self.item)

    @handle("remove_button", "click")
    def remove_button_click(self, **event_args):
        if confirm("Take “%s” out of your grow plan? Its weekly hearts go too." % self.item["name"],
                   buttons=[("Keep it", False), ("Remove", True)], role="app-dialog"):
            if state.call("plan_remove", self.item["id"]):
                self.parent.raise_event("x-changed", item=None)
