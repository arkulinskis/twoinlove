from anvil import *
import anvil.server

from ._anvil_designer import ToolTemplate
from ... import router, state, yb

LIVE = {  # tools that have a page of their own to do them on
    "time-out": ("pause", "Do it now: pause this argument", "A time to come back, words to say, slow breathing. Only on this device."),
    "repair-attempts": ("draft", "Find your words", "Look at a hurt sentence and put your own words in a calmer order."),
    "soft-startup": ("draft", "Try it on a real sentence", "Look at a hurt sentence and put your own words in a calmer order."),
    "i-statements": ("draft", "Try it on a real sentence", "Look at a hurt sentence and put your own words in a calmer order."),
    "five-part-apology": ("draft", "Try it on a real sentence", "It points at a \"sorry, but\" before your partner does."),
    "appreciation": ("good", "Keep it on your good list", "Small good things, written down for a hard week."),
    "weekly-check-in": ("evening", "Pick your evenings", "Ten minutes in four parts, on the days you choose."),
    "thirty-six": ("apart", "Answer apart, open together", "Both answer first, then both answers open."),
}
WHO = {"together": "Together", "solo": "On your own", "either": "Alone or together"}


class Tool(ToolTemplate):
    """#tool/<id>: one tool: steps, words to use (with the partner's name), the widget (timer, breathing, cards,
    Box Room), why it works, what it helps with, Add to my grow plan and the Baloney button."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        t = yb.tool(list(args)[0] if args else "")
        if not t:
            router.replace("tools")
            t = yb.tool(yb.tools()[0]["id"])
        self.t = t
        self.page_title = t["name"]
        state.set_attr(self.back_link, "href", router.href("tools", t["cat"]))
        self.back_text.text = t["cat_name"]
        self.meta.text = "%s · %s" % (t["time"], WHO.get(t["who"], ""))
        self.title.text = t["name"]
        state.heading(self.title, 1)
        self.line.text = t["line"]
        self.baloney.ref = t["id"]
        self.baloney.title = t["name"]
        w = t.get("widget") or ""
        self.timer_box.visible = w.startswith("timer:")
        if w.startswith("timer:"):
            self.timer.minutes = int(w.split(":")[1])
            self.timer.label = "A %d-minute timer for this, right here." % int(w.split(":")[1])
        self.breath_box.visible = w == "breath"
        self.deck_link.visible = w.startswith("deck:")
        if w.startswith("deck:"):
            d = yb.deck(w.split(":")[1]) or {}
            state.set_attr(self.deck_link, "href", router.href("cards", w.split(":")[1]))
            self.deck_text.text = "%s: %s questions to take turns with." % (d.get("name", "Cards"), len(d.get("cards") or []))
        self.box_link.visible = w == "box"
        self.steps_panel.items = [{"n": i + 1, "text": s} for i, s in enumerate(t["steps"])]
        state.set_control_attr(self.name_box, "aria-label", "Your partner's name")
        self._script()
        self.watch.text = t["watch"]
        self.why.text = t["why"]
        self.knots_panel.items = [{"href": router.href("knot", k["id"]), "label": k["name"]} for k in t["knots"]]
        self.knots_sec.visible = bool(t["knots"])
        self.lessons_panel.items = [{"href": router.href("lesson", le["id"]), "name": le["name"], "line": le["course"],
                                     "meta": "%d min lesson" % le["mins"], "icon": "book"} for le in t["lessons"]]
        self.lessons_sec.visible = bool(t["lessons"])
        self.source.text = "Sources: " + t["source"]
        self.plan_link.visible = False
        self.in_plan = False
        live = LIVE.get(t["id"])
        self.live_link.visible = bool(live)
        if live:
            state.set_attr(self.live_link, "href", router.href(live[0]))
            self.dom_nodes["live_name"].textContent, self.dom_nodes["live_text"].textContent = live[1], live[2]

    def _script(self):
        lines = self.t.get("script") or []
        self.script_sec.visible = bool(lines)
        has_name = bool(yb.partner())
        self.name_row.visible = not has_name and any("{partner}" in s for s in lines)
        self.script_panel.items = [{"text": yb.fill(s)} for s in lines]

    @handle("", "show")
    def form_show(self, **event_args):
        done = state.call_quiet("reviews_public")
        v = done.get("tool/" + self.t["id"]) if isinstance(done, dict) else None
        if v:  # only complete reviews that an admin switched on (Reviews.py)
            self.reviewed.text = "Reviewed by %s, %s (%s), on %s. What was reviewed: %s" % (
                v["name"], v["title"], v["licence"], v["reviewed_on"], v["what"])
            self.reviewed.visible = True
        if state.me():
            r = state.call_quiet("plan_list")
            if isinstance(r, dict):
                self.in_plan = any(p["tool"] == self.t["id"] for p in r["items"])
                self.plan_button.visible = not self.in_plan
                self.plan_link.visible = self.in_plan

    @handle("name_button", "click")
    def name_button_click(self, **event_args):
        name = (self.name_box.text or "").strip()
        if not name:
            state.toast("Type a name first.", "error")
            return
        if yb.set_partner(name):
            self._script()

    @handle("name_box", "pressed_enter")
    def name_box_pressed_enter(self, **event_args):
        self.name_button_click()

    @handle("plan_button", "click")
    def plan_button_click(self, **event_args):
        if not state.me():
            router.remember_after(router.href("tool", self.t["id"]))
            router.go("auth", "signup")
            return
        if state.call("plan_add", self.t["id"]):
            state.toast("Added to your grow plan.", "ok")
            self.plan_button.visible = False
            self.plan_link.visible = True
