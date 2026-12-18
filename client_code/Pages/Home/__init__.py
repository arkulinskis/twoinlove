from anvil import *
import anvil.server

from ._anvil_designer import HomeTemplate
from ... import router, state, yb


class Home(HomeTemplate):
    """#home ("Our place"): the partner's name, today's question, next lesson, the Box Room, the grow plan (vine)
    and the last check-up, from one server call (home_summary)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        me = state.me() or {}
        first = (me.get("name") or "there").split(" ")[0]
        self.hello.text = "Hello, %s" % first
        state.heading(self.hello, 1)
        d = anvil.server.call("home_summary")
        me["partner_name"] = d["partner_name"]
        self.partner_card.visible = not d["partner_name"]
        state.set_control_attr(self.partner_box, "aria-label", "Your partner's name")
        if d["partner_name"]:
            self.hello.text = "Hello, %s. How are you and %s?" % (first, d["partner_name"])
        # today's question
        t = yb.today()
        if t:
            self.today_text.text = yb.fill(t["text"])
            self.today_deck.text = "From the %s deck: more like this" % t["deck_name"]
            state.set_attr(self.today_link, "href", router.href("cards", t["deck"]))
            self.today_baloney.ref = "%s:%d" % (t["deck"], t["n"])
            self.today_baloney.title = "%s deck, card %d" % (t["deck_name"], t["n"] + 1)
        # lessons
        total = len(yb.all_lessons())
        done = len([k for k in d["lessons"]])
        nxt = yb.next_lesson()
        self.learn_line.text = ("%d of %d lessons done. Next: %s" % (done, total, nxt["name"])) if nxt else \
            "All %d lessons done. Lovely work. Revisit any time." % total
        self.learn_fill.style["width"] = "%d%%" % (100 * done // max(1, total))
        state.set_attr(self.learn_track, "aria-label", "%d of %d lessons done" % (done, total))
        state.set_attr(self.learn_link, "href", router.href("lesson", nxt["id"]) if nxt else "#learn")
        # boxes
        b = d["boxes"]
        if b["sealed"] or b["packed"]:
            self.box_line.text = "%s sealed, %s still packed." % (state.plural(b["sealed"], "box", "boxes"),
                                                                    state.plural(b["packed"], "box", "boxes"))
        else:
            self.box_line.text = "Nothing boxed yet. Is there one old thing that keeps coming back?"
        # plan
        plan = d["plan"]
        ticks = sum(len([w for w in p["weeks"] if w["on"]]) for p in plan)
        self.vine.level = min(11, ticks)
        if plan:
            this = len([p for p in plan if p["this_week"]])
            self.plan_line.text = "%d of %s done this week." % (this, state.plural(len(plan), "thing"))
        else:
            self.plan_line.text = "Pick a tool or two to practise each week. Every tick grows the vine."
        # check-ups
        c = d["checkups"].get("checkup")
        if c:
            check = yb.check("checkup") or {}
            dims = check.get("dims") or {}
            bars = sorted([{"name": dims.get(k, {}).get("name", k), "value": v} for k, v in c["scores"].items()],
                          key=lambda x: x["value"])[:3]
            for x in bars:
                x["tone"] = "low" if x["value"] < 50 else "mid" if x["value"] < 75 else "high"
            self.check_panel.items = bars
            self.check_line.text = "Your relationship check-up on %s. Where to look first:" % state.short_date(c["when"])
        else:
            self.check_panel.visible = False
            self.check_line.text = "Six minutes, 30 statements: see which parts of your relationship need care first."

    @handle("partner_button", "click")
    def partner_button_click(self, **event_args):
        name = (self.partner_box.text or "").strip()
        if len(name) < 1:
            state.toast("Type a name first.", "error")
            return
        if yb.set_partner(name):
            state.toast("Saved. Scripts will say %s now." % name, "ok")
            router.go("home")
