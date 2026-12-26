from anvil import *
import anvil.server

from ._anvil_designer import HomeTemplate
from ... import router, state, yb


class Home(HomeTemplate):
    """#home ("Our place"): the cords (grow plan ticks loosen them and add leaves, packed boxes stand beside them), the
    partner's name, today's question, and two lists of plain rows, from one server call (home_summary)."""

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
        # the cords
        plan, b = d["plan"], d["boxes"]
        ticks = sum(len([w for w in p["weeks"] if w["on"]]) for p in plan)
        packed = b["sealed"] + b["packed"]
        self.cords.begin(min(1.0, ticks / 8.0), ticks, packed)
        if ticks:
            self.cord_line.text = "Every tick in your grow plan loosens the cords a little and adds a leaf: %s so far.%s" % (
                state.plural(ticks, "tick"), " Beside them: %s you packed." % state.plural(packed, "box", "boxes") if packed else "")
        else:
            self.cord_line.text = "These cords are yours. Pick a small tool, tick it the week you do it, and they loosen a little each time."
        # for two
        c, e = d["couple"], d["evening"]
        who = c["partner"] or d["partner_name"] or "your partner"
        if c["linked"]:
            link = "Linked with %s. See the full list of what they can read." % c["partner"]
        elif c["pending"] == "answer":
            link = "%s used your code. Say yes or no." % c["who"]
        elif c["pending"]:
            link = "You started a link. Nothing is shared yet."
        else:
            link = "Nothing. You can link two accounts and share single lines, if you both want to."
        names = {"MO": "Mon", "TU": "Tue", "WE": "Wed", "TH": "Thu", "FR": "Fri", "SA": "Sat", "SU": "Sun"}
        days = e["both"] or e["days"]
        self.two_panel.items = [
            {"href": "#evening", "icon": "clock", "name": "Ten-minute evening", "line": "%s, around %s." % (", ".join(names[x] for x in days), e["time"]) if days else "Four small parts, on days you choose."},
            {"href": "#apart", "icon": "mail", "name": "Answer apart, open together", "line": "One question, two sealed answers."},
            {"href": "#good", "icon": "heart", "name": "Our good list", "line": "%s from you, for a hard week." % state.plural(d["good"], "line") if d["good"] else "Write down one good thing about you two."},
            {"href": "#draft", "icon": "edit", "name": "Repair drafts", "line": "Say the hard thing to %s in calmer words, your own." % who},
            {"href": "#shared", "icon": "lock", "name": "What your partner can see", "line": link}]
        # for one
        total, done, nxt = len(yb.all_lessons()), len(d["lessons"]), yb.next_lesson()
        check = d["checkups"].get("checkup")
        this = len([p for p in plan if p["this_week"]])
        self.me_panel.items = [
            {"href": "#plan", "icon": "sprout", "name": "Grow plan", "line": "%d of %s done this week." % (this, state.plural(len(plan), "thing")) if plan else "Pick a tool or two to practise each week."},
            {"href": "#boxes", "icon": "box", "name": "The Box Room", "line": "%s sealed, %s still packed." % (state.plural(b["sealed"], "box", "boxes"), state.plural(b["packed"], "box", "boxes")) if packed else "Is there one old thing that keeps coming back?"},
            {"href": "#checks", "icon": "pulse", "name": "Check-ups", "line": "Last one on %s." % state.short_date(check["when"]) if check else "Six minutes: which parts need care first."},
            {"href": router.href("lesson", nxt["id"]) if nxt else "#learn", "icon": "book", "name": "Keep learning", "line": ("%d of %d lessons done. Next: %s" % (done, total, nxt["name"])) if nxt else "All %d lessons done." % total}]
        self.learn_fill.style["width"] = "%d%%" % (100 * done // max(1, total))
        state.set_attr(self.learn_track, "aria-label", "%d of %d lessons done" % (done, total))
        self.check_part.visible = bool(check)
        if check:
            dims = (yb.check("checkup") or {}).get("dims") or {}
            bars = sorted([{"name": dims.get(k, {}).get("name", k), "value": v} for k, v in check["scores"].items()], key=lambda x: x["value"])[:3]
            for x in bars:
                x["tone"] = "low" if x["value"] < 50 else "mid" if x["value"] < 75 else "high"
            self.check_panel.items = bars

    @handle("partner_button", "click")
    def partner_button_click(self, **event_args):
        name = (self.partner_box.text or "").strip()
        if len(name) < 1:
            state.toast("Type a name first.", "error")
            return
        if yb.set_partner(name):
            state.toast("Saved. Scripts will say %s now." % name, "ok")
            router.go("home")
