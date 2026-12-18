"""One-off generator (kept for reference): writes Twoinlove's page Forms. python -I tools/forms_pages.py
The forms are the source of truth once written; edit them, not this file."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {}


def page(body, cls=""):
    return ('<anvil-form layout="Twoinlove.Layouts.Shell">\n  <anvil-block slot="content">\n    <div class="ui-wrap %s">\n'
            % cls + body + '\n    </div>\n  </anvil-block>\n</anvil-form>\n')


# ============================================================================================ Home
FILES["Pages/Home/form_template.html"] = page(r'''      <div class="hm-head">
        <div>
          <anvil-component type="Label" name="hello" prop:role='["page-title"]'></anvil-component>
          <p class="muted hm-motto">No undo for the past. Boxes for what's done, and new ways to grow together.</p>
        </div>
      </div>

      <div class="ui-card hm-partner" anvil:name="partner_card">
        <div>
          <h2 class="hm-h">What do you call your partner?</h2>
          <p class="muted small">Scripts and cards use the name, so they sound like you. Only you see it.</p>
        </div>
        <div class="ui-row hm-partner-row">
          <anvil-component type="TextBox" name="partner_box" prop:placeholder="A name or a pet name"></anvil-component>
          <anvil-component type="Button" name="partner_button" prop:text="Save" prop:role='["btn", "btn-primary"]'></anvil-component>
        </div>
      </div>

      <section class="hm-today">
        <div class="hm-today-card">
          <span class="hm-today-cap">Today's question for the two of you</span>
          <anvil-component type="Label" name="today_text" prop:role='["today-text"]'></anvil-component>
          <div class="ui-row between hm-today-foot">
            <a anvil:name="today_link" class="small"><anvil-component type="Label" name="today_deck" prop:role='["chip-text"]'></anvil-component></a>
            <anvil-component type="Twoinlove.Components.Baloney" name="today_baloney" prop:kind="card"></anvil-component>
          </div>
        </div>
      </section>

      <div class="hm-grid">
        <section class="ui-card hm-panel">
          <div class="hm-panel-head"><i class="ic ic-book"></i><h2 class="hm-h">Keep learning</h2></div>
          <anvil-component type="Label" name="learn_line" prop:role='["card-line"]'></anvil-component>
          <div class="yb-progress" anvil:name="learn_track" role="img"><span anvil:name="learn_fill"></span></div>
          <a class="ui-btn primary" anvil:name="learn_link">Next lesson <i class="ic ic-arrow"></i></a>
        </section>
        <section class="ui-card hm-panel">
          <div class="hm-panel-head"><i class="ic ic-box"></i><h2 class="hm-h">The Box Room</h2></div>
          <anvil-component type="Label" name="box_line" prop:role='["card-line"]'></anvil-component>
          <a class="ui-btn" href="#boxes">Open the Box Room <i class="ic ic-arrow"></i></a>
        </section>
        <section class="ui-card hm-panel">
          <div class="hm-panel-head"><i class="ic ic-sprout"></i><h2 class="hm-h">Growing together</h2></div>
          <anvil-component type="Label" name="plan_line" prop:role='["card-line"]'></anvil-component>
          <anvil-component type="Twoinlove.Components.Vine" name="vine" prop:level="0"></anvil-component>
          <a class="ui-btn" href="#plan">Your grow plan <i class="ic ic-arrow"></i></a>
        </section>
        <section class="ui-card hm-panel">
          <div class="hm-panel-head"><i class="ic ic-pulse"></i><h2 class="hm-h">Check-ups</h2></div>
          <anvil-component type="Label" name="check_line" prop:role='["card-line"]'></anvil-component>
          <anvil-component type="RepeatingPanel" name="check_panel" prop:item_template="Twoinlove.Items.Bar" prop:role='["bars"]'></anvil-component>
          <a class="ui-btn" href="#checks">Take a check-up <i class="ic ic-arrow"></i></a>
        </section>
      </div>

      <section class="hm-more">
        <h2 class="hm-h">Where to next</h2>
        <div class="hm-links">
          <a href="#knots" class="hm-link"><i class="ic ic-knot"></i><span><b>Untangle a knot</b><small>Name the problem, see what helps</small></span></a>
          <a href="#cards" class="hm-link"><i class="ic ic-cards"></i><span><b>Talk cards</b><small>Questions for tonight</small></span></a>
          <a href="#tools" class="hm-link"><i class="ic ic-sprout"></i><span><b>Ways to grow</b><small>Tools you can try this week</small></span></a>
          <a href="#safety" class="hm-link"><i class="ic ic-shield"></i><span><b>Safety and help</b><small>When it's more than a knot</small></span></a>
        </div>
      </section>''', "hm")
FILES["Pages/Home/__init__.py"] = r'''from anvil import *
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
'''

# ============================================================================================ Knots
FILES["Pages/Knots/form_template.html"] = page(r'''      <div class="ui-page-head kn-head">
        <div>
          <h1>Untangle a knot</h1>
          <p class="muted">Find what's going on between you, in plain words. Each knot says what it looks like, what's under it, and what helps.</p>
        </div>
      </div>
      <div class="yb-search" role="search">
        <i class="ic ic-search" aria-hidden="true"></i>
        <anvil-component type="TextBox" name="search_box" prop:placeholder="Say it your way: we fight about chores, no sex, my partner shuts down..."></anvil-component>
        <anvil-component type="Button" name="search_button" prop:text="Find it" prop:role='["btn", "btn-primary"]'></anvil-component>
      </div>
      <nav class="yb-chips" aria-label="Areas">
        <anvil-component type="RepeatingPanel" name="chips_panel" prop:item_template="Twoinlove.Items.Chip" prop:role='["contents"]'></anvil-component>
      </nav>
      <anvil-component type="Label" name="result_line" prop:role='["fine-print", "kn-result"]'></anvil-component>
      <anvil-component type="RepeatingPanel" name="cards_panel" prop:item_template="Twoinlove.Items.Card" prop:role='["card-grid"]'></anvil-component>
      <div class="ui-empty" anvil:name="empty">
        <i class="ic ic-knot"></i>
        <h2>Nothing matched that</h2>
        <p>Try other words (fight, money, sex, in-laws, phone, trust), or browse the areas above. The <a href="#checks">check-up</a> can also point you to the right knot.</p>
      </div>
      <div class="kn-foot ui-card flat">
        <h2 class="hm-h">Not sure which knot it is?</h2>
        <p class="muted">The relationship check-up takes six minutes and ranks where to look first.</p>
        <a class="ui-btn" href="#check/checkup">Take the check-up <i class="ic ic-arrow"></i></a>
      </div>''')
FILES["Pages/Knots/__init__.py"] = r'''from anvil import *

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
        area, q = "", ""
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
'''

# ============================================================================================ Knot
FILES["Pages/Knot/form_template.html"] = page(r'''      <div class="ui-narrow kt">
        <a class="yb-back" anvil:name="back_link"><i class="ic ic-back"></i><anvil-component type="Label" name="back_text" prop:role='["chip-text"]'></anvil-component></a>
        <div class="kt-urgent" anvil:name="urgent_box" role="note">
          <i class="ic ic-shield" aria-hidden="true"></i>
          <div><b>This isn't a knot to fix together.</b> If you feel afraid of your partner, your safety comes first. <a href="#safety">See help lines and a quick-exit button</a>.</div>
        </div>
        <div class="kt-title">
          <anvil-component type="Label" name="area" prop:role='["badge", "badge-brand"]'></anvil-component>
          <anvil-component type="Label" name="title" prop:role='["page-title"]'></anvil-component>
          <anvil-component type="Label" name="line" prop:role='["lead"]'></anvil-component>
          <anvil-component type="Twoinlove.Components.Baloney" name="baloney" prop:kind="knot"></anvil-component>
        </div>

        <section class="kt-sec">
          <h2>What it looks like</h2>
          <div role="list"><anvil-component type="RepeatingPanel" name="signs_panel" prop:item_template="Twoinlove.Items.Li" prop:role='["li-list"]'></anvil-component></div>
        </section>
        <section class="kt-sec">
          <h2>What's under it</h2>
          <anvil-component type="Label" name="under" prop:role='["para"]'></anvil-component>
        </section>
        <section class="kt-myth">
          <div class="kt-myth-a"><span class="kt-myth-cap">What people think</span><anvil-component type="Label" name="myth" prop:role='["para"]'></anvil-component></div>
          <div class="kt-myth-b"><span class="kt-myth-cap">What's true</span><anvil-component type="Label" name="truth" prop:role='["para"]'></anvil-component></div>
        </section>
        <section class="kt-sec">
          <h2>What helps</h2>
          <div role="list"><anvil-component type="RepeatingPanel" name="steps_panel" prop:item_template="Twoinlove.Items.Step" prop:role='["step-list"]'></anvil-component></div>
        </section>
        <section class="kt-motto">
          <div class="kt-motto-box"><i class="ic ic-box" aria-hidden="true"></i><div><b>Put in a box</b><anvil-component type="Label" name="box" prop:role='["para"]'></anvil-component></div></div>
          <div class="kt-motto-grow"><i class="ic ic-sprout" aria-hidden="true"></i><div><b>Grow together</b><anvil-component type="Label" name="grow" prop:role='["para"]'></anvil-component></div></div>
        </section>
        <section class="kt-sec">
          <h2>Tools to try</h2>
          <anvil-component type="RepeatingPanel" name="tools_panel" prop:item_template="Twoinlove.Items.Card" prop:role='["card-grid", "two"]'></anvil-component>
        </section>
        <section class="kt-sec" anvil:name="lessons_sec">
          <h2>Learn more</h2>
          <anvil-component type="RepeatingPanel" name="lessons_panel" prop:item_template="Twoinlove.Items.Card" prop:role='["card-grid", "two"]'></anvil-component>
        </section>
        <section class="kt-pro">
          <h2>When to get help</h2>
          <anvil-component type="Label" name="pro" prop:role='["para"]'></anvil-component>
        </section>
        <anvil-component type="Label" name="source" prop:role='["source"]'></anvil-component>
        <section class="kt-sec">
          <h2>Other knots in this area</h2>
          <div class="yb-chips"><anvil-component type="RepeatingPanel" name="more_panel" prop:item_template="Twoinlove.Items.Chip" prop:role='["contents"]'></anvil-component></div>
        </section>
      </div>''')
FILES["Pages/Knot/__init__.py"] = r'''from anvil import *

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
'''

# ============================================================================================ Tools
FILES["Pages/Tools/form_template.html"] = page(r'''      <div class="ui-page-head">
        <div>
          <h1>Ways to grow</h1>
          <p class="muted">Small, tested things to try this week: some together, some on your own. Add the ones you like to your grow plan.</p>
        </div>
      </div>
      <nav class="yb-chips" aria-label="Kinds of tools">
        <anvil-component type="RepeatingPanel" name="chips_panel" prop:item_template="Twoinlove.Items.Chip" prop:role='["contents"]'></anvil-component>
      </nav>
      <anvil-component type="Label" name="result_line" prop:role='["fine-print", "kn-result"]'></anvil-component>
      <anvil-component type="RepeatingPanel" name="cards_panel" prop:item_template="Twoinlove.Items.Card" prop:role='["card-grid"]'></anvil-component>''')
FILES["Pages/Tools/__init__.py"] = r'''from anvil import *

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
'''

# ============================================================================================ Tool
FILES["Pages/Tool/form_template.html"] = page(r'''      <div class="ui-narrow kt">
        <a class="yb-back" anvil:name="back_link"><i class="ic ic-back"></i><anvil-component type="Label" name="back_text" prop:role='["chip-text"]'></anvil-component></a>
        <div class="kt-title">
          <anvil-component type="Label" name="meta" prop:role='["badge", "badge-brand"]'></anvil-component>
          <anvil-component type="Label" name="title" prop:role='["page-title"]'></anvil-component>
          <anvil-component type="Label" name="line" prop:role='["lead"]'></anvil-component>
          <div class="ui-row tl-actions">
            <anvil-component type="Button" name="plan_button" prop:text="Add to my grow plan" prop:role='["btn", "btn-primary", "ic-sprout"]'></anvil-component>
            <a class="ui-btn" anvil:name="plan_link" href="#plan">In your grow plan <i class="ic ic-check"></i></a>
            <anvil-component type="Twoinlove.Components.Baloney" name="baloney" prop:kind="tool"></anvil-component>
          </div>
        </div>

        <div anvil:name="timer_box" class="tl-widget"><anvil-component type="Twoinlove.Components.Timer" name="timer" prop:minutes="20"></anvil-component></div>
        <div anvil:name="breath_box" class="tl-widget"><anvil-component type="Twoinlove.Components.Breath" name="breath"></anvil-component></div>
        <a anvil:name="deck_link" class="tl-widget tl-deck"><i class="ic ic-cards"></i><span><b>Open the cards</b><anvil-component type="Label" name="deck_text" prop:role='["card-line"]'></anvil-component></span><i class="ic ic-arrow"></i></a>
        <a anvil:name="box_link" href="#boxes" class="tl-widget tl-deck"><i class="ic ic-box"></i><span><b>Go to the Box Room</b><span class="small muted">Pack it, seal it, choose a lid rule.</span></span><i class="ic ic-arrow"></i></a>

        <section class="kt-sec">
          <h2>How to do it</h2>
          <div role="list"><anvil-component type="RepeatingPanel" name="steps_panel" prop:item_template="Twoinlove.Items.Step" prop:role='["step-list"]'></anvil-component></div>
        </section>
        <section class="kt-sec tl-script" anvil:name="script_sec">
          <h2>Words you can use</h2>
          <div class="ui-row tl-name" anvil:name="name_row">
            <anvil-component type="TextBox" name="name_box" prop:placeholder="Your partner's name"></anvil-component>
            <anvil-component type="Button" name="name_button" prop:text="Use this name" prop:role='["btn", "btn-sm"]'></anvil-component>
          </div>
          <anvil-component type="RepeatingPanel" name="script_panel" prop:item_template="Twoinlove.Items.Para" prop:role='["script-list"]'></anvil-component>
        </section>
        <section class="kt-watch">
          <i class="ic ic-info" aria-hidden="true"></i><div><b>Watch out for</b><anvil-component type="Label" name="watch" prop:role='["para"]'></anvil-component></div>
        </section>
        <section class="kt-sec">
          <h2>Why it works</h2>
          <anvil-component type="Label" name="why" prop:role='["para"]'></anvil-component>
        </section>
        <section class="kt-sec" anvil:name="knots_sec">
          <h2>Helps with</h2>
          <div class="yb-chips"><anvil-component type="RepeatingPanel" name="knots_panel" prop:item_template="Twoinlove.Items.Chip" prop:role='["contents"]'></anvil-component></div>
        </section>
        <section class="kt-sec" anvil:name="lessons_sec">
          <h2>Learn more</h2>
          <anvil-component type="RepeatingPanel" name="lessons_panel" prop:item_template="Twoinlove.Items.Card" prop:role='["card-grid", "two"]'></anvil-component>
        </section>
        <anvil-component type="Label" name="source" prop:role='["source"]'></anvil-component>
      </div>''')
FILES["Pages/Tool/__init__.py"] = r'''from anvil import *
import anvil.server

from ._anvil_designer import ToolTemplate
from ... import router, state, yb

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

    def _script(self):
        lines = self.t.get("script") or []
        self.script_sec.visible = bool(lines)
        has_name = bool(yb.partner())
        self.name_row.visible = not has_name and any("{partner}" in s for s in lines)
        self.script_panel.items = [{"text": yb.fill(s)} for s in lines]

    @handle("", "show")
    def form_show(self, **event_args):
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
'''

# ============================================================================================ Learn
FILES["Pages/Learn/form_template.html"] = page(r'''      <div class="ui-page-head">
        <div>
          <h1>Learn how love works</h1>
          <p class="muted">Six short courses, four lessons each. Every lesson is a few minutes of reading and three quick questions.</p>
        </div>
        <div class="ln-prog">
          <anvil-component type="Label" name="progress" prop:role='["ln-count"]'></anvil-component>
          <div class="yb-progress" anvil:name="track" role="img"><span anvil:name="fill"></span></div>
        </div>
      </div>
      <anvil-component type="Label" name="guest_note" prop:role='["msg-note"]' prop:text="Your progress is kept in this browser. Sign up to keep it on every device."></anvil-component>
      <anvil-component type="RepeatingPanel" name="courses_panel" prop:item_template="Twoinlove.Items.CourseBlock" prop:role='["courses"]'></anvil-component>
      <section class="ln-also">
        <a class="hm-link" href="#cards"><i class="ic ic-cards"></i><span><b>Talk cards</b><small>Eight decks of questions to ask each other</small></span></a>
        <a class="hm-link" href="#checks"><i class="ic ic-pulse"></i><span><b>Check-ups</b><small>See where you stand, in a few minutes</small></span></a>
      </section>''')
FILES["Pages/Learn/__init__.py"] = r'''from anvil import *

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
'''

# ============================================================================================ Lesson
FILES["Pages/Lesson/form_template.html"] = page(r'''      <div class="ui-narrow ls">
        <a class="yb-back" href="#learn"><i class="ic ic-back"></i><anvil-component type="Label" name="crumb" prop:role='["chip-text"]'></anvil-component></a>
        <div class="kt-title">
          <anvil-component type="Label" name="meta" prop:role='["badge", "badge-brand"]'></anvil-component>
          <anvil-component type="Label" name="title" prop:role='["page-title"]'></anvil-component>
          <anvil-component type="Twoinlove.Components.Baloney" name="baloney" prop:kind="lesson"></anvil-component>
        </div>
        <article class="ls-read">
          <anvil-component type="RepeatingPanel" name="read_panel" prop:item_template="Twoinlove.Items.Para"></anvil-component>
        </article>
        <div class="ls-key"><i class="ic ic-heart" aria-hidden="true"></i><div><b>Take this with you</b><anvil-component type="Label" name="key" prop:role='["para"]'></anvil-component></div></div>
        <section class="kt-sec">
          <h2>Three quick questions</h2>
          <anvil-component type="RepeatingPanel" name="quiz_panel" prop:item_template="Twoinlove.Items.QuizQ" prop:role='["quiz-list"]'></anvil-component>
          <anvil-component type="Label" name="result" prop:role='["msg-note"]' prop:visible="false"></anvil-component>
        </section>
        <section class="kt-sec">
          <h2>Try it this week</h2>
          <anvil-component type="RepeatingPanel" name="try_panel" prop:item_template="Twoinlove.Items.Card" prop:role='["card-grid"]'></anvil-component>
        </section>
        <anvil-component type="Label" name="source" prop:role='["source"]'></anvil-component>
        <nav class="ls-nav" aria-label="Lessons">
          <a anvil:name="prev_link" class="ui-btn ghost"><i class="ic ic-back"></i><anvil-component type="Label" name="prev_text" prop:role='["chip-text"]'></anvil-component></a>
          <a anvil:name="next_link" class="ui-btn primary"><anvil-component type="Label" name="next_text" prop:role='["chip-text"]'></anvil-component><i class="ic ic-arrow"></i></a>
        </nav>
      </div>''')
FILES["Pages/Lesson/__init__.py"] = r'''from anvil import *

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
'''

# ============================================================================================ Checks
FILES["Pages/Checks/form_template.html"] = page(r'''      <div class="ui-page-head">
        <div>
          <h1>Check-ups</h1>
          <p class="muted">A few honest minutes, then a picture of where you are and where to start. These are our own checks for reflection, not tests that diagnose anyone.</p>
        </div>
      </div>
      <anvil-component type="RepeatingPanel" name="cards_panel" prop:item_template="Twoinlove.Items.Card" prop:role='["card-grid"]'></anvil-component>''')
FILES["Pages/Checks/__init__.py"] = r'''from anvil import *

from ._anvil_designer import ChecksTemplate
from ... import router, yb

ICONS = {"checkup": "pulse", "horsemen": "bolt", "attachment": "users", "conflict": "chat", "feel-loved": "heart",
         "ready-box": "box", "safety": "shield"}


class Checks(ChecksTemplate):
    """#checks: the list of check-ups."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.cards_panel.items = [{"href": router.href("check", c["id"]), "name": c["name"], "line": c["line"],
                                   "meta": "%s · %d statements" % (c["time"], c["n"]), "icon": ICONS.get(c["id"], "pulse"),
                                   "tone": "urgent" if c["id"] == "safety" else ""} for c in yb.checks()]
'''

# ============================================================================================ Check
FILES["Pages/Check/form_template.html"] = page(r'''      <div class="ui-narrow ck">
        <a class="yb-back" href="#checks"><i class="ic ic-back"></i><span>All check-ups</span></a>
        <div class="kt-title">
          <anvil-component type="Label" name="meta" prop:role='["badge", "badge-brand"]'></anvil-component>
          <anvil-component type="Label" name="title" prop:role='["page-title"]'></anvil-component>
          <anvil-component type="Label" name="intro" prop:role='["lead"]'></anvil-component>
        </div>
        <div anvil:name="questions_part">
          <anvil-component type="RepeatingPanel" name="q_panel" prop:item_template="Twoinlove.Items.CheckQ" prop:role='["cq-list"]'></anvil-component>
          <div class="ck-bar">
            <anvil-component type="Label" name="count" prop:role='["fine-print"]'></anvil-component>
            <anvil-component type="Button" name="done_button" prop:text="Show my results" prop:role='["btn", "btn-primary", "btn-lg"]'></anvil-component>
          </div>
        </div>
        <div anvil:name="results_part" class="ck-results">
          <div class="ck-danger" anvil:name="danger_box" role="alert">
            <i class="ic ic-shield" aria-hidden="true"></i>
            <div><b>Some of what you said is about safety, not a knot.</b> Threats, force, control and fear aren't fixed with communication tools or couples therapy. You deserve to be safe: talk to a domestic-abuse advocate, confidentially. <a href="#safety">Help lines and a quick-exit button</a>.</div>
          </div>
          <anvil-component type="Label" name="headline" prop:role='["sec-title"]'></anvil-component>
          <anvil-component type="Label" name="summary" prop:role='["para"]'></anvil-component>
          <anvil-component type="Label" name="last_time" prop:role='["fine-print"]'></anvil-component>
          <anvil-component type="RepeatingPanel" name="bars_panel" prop:item_template="Twoinlove.Items.Bar" prop:role='["bars"]'></anvil-component>
          <anvil-component type="Label" name="note" prop:role='["msg-note"]'></anvil-component>
          <section class="kt-sec" anvil:name="knots_sec">
            <h2>Knots to look at</h2>
            <anvil-component type="RepeatingPanel" name="knots_panel" prop:item_template="Twoinlove.Items.Card" prop:role='["card-grid", "two"]'></anvil-component>
          </section>
          <section class="kt-sec" anvil:name="tools_sec">
            <h2>Tools to try</h2>
            <anvil-component type="RepeatingPanel" name="tools_panel" prop:item_template="Twoinlove.Items.Card" prop:role='["card-grid", "two"]'></anvil-component>
          </section>
          <anvil-component type="Label" name="saved" prop:role='["fine-print"]'></anvil-component>
          <div class="ui-row ck-after">
            <anvil-component type="Button" name="again_button" prop:text="Take it again" prop:role='["btn", "ic-refresh"]'></anvil-component>
            <anvil-component type="Twoinlove.Components.Baloney" name="baloney" prop:kind="check"></anvil-component>
          </div>
        </div>
      </div>''')
FILES["Pages/Check/__init__.py"] = r'''from anvil import *
import anvil.server
from anvil.js import window

from ._anvil_designer import CheckTemplate
from ... import router, state, yb

NEUTRAL = ("conflict", "feel-loved")  # dims that describe you, with no "healthier" end


def knot_item(k):
    return {"href": router.href("knot", k["id"]), "name": k["name"], "line": k["line"], "meta": k["area_name"],
            "icon": k["icon"], "tone": "urgent" if k.get("urgent") else ""}


def tool_item(t):
    return {"href": router.href("tool", t["id"]), "name": t["name"], "line": t["line"],
            "meta": "%s · %s" % (t["cat_name"], t["time"]), "icon": t["icon"]}


def tone(v):
    return "low" if v < 50 else "mid" if v < 75 else "high"


class Check(CheckTemplate):
    """#check/<id>: the statements, then the results: bars per part (higher = healthier, except the descriptive
    checks), a quadrant for attachment, flags for the safety check (never saved). Members' results are saved and
    compared with last time."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        c = yb.check(list(args)[0] if args else "")
        if not c:
            router.replace("checks")
            c = yb.check("checkup")
        self.c = c
        self.page_title = c["name"]
        self.meta.text = "%s · %d statements" % (c["time"], len(c["items"]))
        self.title.text = c["name"]
        state.heading(self.title, 1)
        self.intro.text = c["intro"]
        self.baloney.ref = c["id"]
        self.baloney.title = c["name"] + " (results)"
        self.q_panel.add_event_handler("x-answer", self._answered)
        self._start()

    def _start(self):
        self.items = [{"n": i + 1, "q": it["q"], "scale": self.c["scale"], "v": None} for i, it in enumerate(self.c["items"])]
        self.q_panel.items = self.items
        self.questions_part.visible = True
        self.results_part.visible = False
        self._count()

    def _count(self):
        n = len([i for i in self.items if i["v"] is not None])
        self.count.text = "%d of %d answered" % (n, len(self.items))
        self.done_button.enabled = n == len(self.items)

    def _answered(self, **event_args):
        self._count()

    def _dims(self):
        scale = len(self.c["scale"]) - 1
        sums: dict = {}
        for it, a in zip(self.c["items"], self.items):
            v = a["v"]
            if it.get("rev"):
                v = scale - v
            sums.setdefault(it.get("dim", "all"), []).append(100.0 * v / max(1, scale))
        return {k: int(round(sum(v) / len(v))) for k, v in sums.items()}

    @handle("done_button", "click")
    def done_button_click(self, **event_args):
        c = self.c
        self.questions_part.visible = False
        self.results_part.visible = True
        self.danger_box.visible = False
        self.note.text = c.get("note") or ""
        self.note.visible = bool(c.get("note"))
        knots, tools, scores, result = [], [], {}, ""
        if c["kind"] == "flags":
            flagged = [it for it, a in zip(c["items"], self.items) if it.get("flag") and a["v"] == 1]
            other = [it for it, a in zip(c["items"], self.items) if not it.get("flag") and a["v"] == 1]
            self.danger_box.visible = bool(flagged)
            if flagged:
                self.headline.text = "Please put your safety first"
                self.summary.text = "You answered yes to %s that point to danger or control. That's not your fault, and it isn't a communication problem." % state.plural(len(flagged), "statement")
                knots = ["abuse", "controlling"]
            else:
                self.headline.text = "No red flags in your answers"
                self.summary.text = ("Nothing you said points to danger. %s" % (
                    "The yes answers you gave are hard, but they're knots you can work on together." if other else
                    "If that ever changes, the Safety page is always one tap away in the footer."))
                knots = ["controlling", "jealousy"] if other else []
            self.bars_panel.items = []
            tools = ["self-soothe"]
        elif c["kind"] == "quadrant":
            scores = self._dims()
            anx, avo = scores.get("anxiety", 0), scores.get("avoidance", 0)
            result = "secure" if anx < 50 and avo < 50 else "anxious" if avo < 50 else "avoidant" if anx < 50 else "fearful"
            q = c["quadrants"][result]
            self.headline.text = q.get("name") or result.capitalize()
            self.summary.text = q["text"]
            self.bars_panel.items = [{"name": c["dims"][k]["name"], "value": scores.get(k, 0), "tone": "plain",
                                      "text": c["dims"][k]["high" if scores.get(k, 0) >= 50 else "low"]} for k in ("anxiety", "avoidance")]
            knots, tools = q.get("knots") or [], q.get("tools") or []
        else:
            scores = self._dims()
            neutral = c["id"] in NEUTRAL
            rows = []
            for k, d in c["dims"].items():
                v = scores.get(k, 0)
                rows.append({"key": k, "name": d["name"], "value": v, "tone": "plain" if neutral else tone(v),
                             "text": d["high" if v >= 60 else "low"]})
            if neutral:
                rows.sort(key=lambda r: -r["value"])
                top = rows[:2]
                self.headline.text = "Most like you: " + " and ".join(r["name"] for r in top)
                self.summary.text = "Higher bars are the moves or needs that show up most for you. Neither end is better; knowing them is the point."
            else:
                rows.sort(key=lambda r: r["value"])
                top = rows[:2]
                avg = int(sum(r["value"] for r in rows) / max(1, len(rows)))
                self.headline.text = "Look first at: " + " and ".join(r["name"] for r in top)
                self.summary.text = "Overall %d out of 100. Higher is healthier. The lowest parts are where a little care goes furthest." % avg
            self.bars_panel.items = rows
            for r in top:
                d = c["dims"][r["key"]]
                knots += [x for x in (d.get("knots") or []) if x not in knots]
                tools += [x for x in (d.get("tools") or []) if x not in tools]
        self.knots_panel.items = [knot_item(k) for k in yb.knot_cards(knots[:4])]
        self.tools_panel.items = [tool_item(t) for t in yb.tool_cards(tools[:4])]
        self.knots_sec.visible = bool(knots)
        self.tools_sec.visible = bool(tools)
        self._save(scores, result)
        window.scrollTo(0, 0)

    def _save(self, scores, result):
        self.last_time.text = ""
        if self.c["id"] == "safety":
            self.saved.text = "This check is never saved or sent anywhere: it stayed in your browser."
            return
        if not state.me():
            self.saved.text = "Sign up to keep your results and see how they change over time."
            return
        prev = anvil.server.call("checkups_for", self.c["id"])["items"]
        r = state.call("checkup_save", self.c["id"], scores, result)
        self.saved.text = "Saved to your account. Only you can see it." if r else ""
        if prev and scores:
            p = prev[0]
            same = [k for k in scores if k in p["scores"]]
            if same:
                before = int(sum(p["scores"][k] for k in same) / len(same))
                now = int(sum(scores[k] for k in same) / len(same))
                self.last_time.text = "Last time (%s): %d. Today: %d." % (state.short_date(p["when"]), before, now)

    @handle("again_button", "click")
    def again_button_click(self, **event_args):
        self._start()
        window.scrollTo(0, 0)
'''

# ============================================================================================ Cards
FILES["Pages/Cards/form_template.html"] = page(r'''      <div class="ui-page-head">
        <div>
          <h1>Talk cards</h1>
          <p class="muted">Take turns: one reads a card, both answer. Listen more than you talk. Skip any card, no reason needed.</p>
        </div>
      </div>
      <nav class="yb-chips" aria-label="Decks">
        <anvil-component type="RepeatingPanel" name="chips_panel" prop:item_template="Twoinlove.Items.Chip" prop:role='["contents"]'></anvil-component>
      </nav>
      <div class="cd-stage">
        <div class="cd-card" anvil:name="card">
          <span class="cd-hearts" aria-hidden="true"></span>
          <anvil-component type="Label" name="deck_name" prop:role='["cd-deck"]'></anvil-component>
          <anvil-component type="Label" name="text" prop:role='["cd-text"]'></anvil-component>
          <anvil-component type="Label" name="pos" prop:role='["cd-pos"]'></anvil-component>
        </div>
        <div class="ui-row cd-controls">
          <anvil-component type="Button" name="prev_button" prop:text="Back" prop:role='["btn", "ic-back"]'></anvil-component>
          <anvil-component type="Button" name="shuffle_button" prop:text="Shuffle" prop:role='["btn", "btn-ghost", "ic-dice"]'></anvil-component>
          <anvil-component type="Button" name="next_button" prop:text="Next card" prop:role='["btn", "btn-primary"]'></anvil-component>
        </div>
        <div class="cd-foot">
          <anvil-component type="Label" name="deck_line" prop:role='["fine-print"]'></anvil-component>
          <anvil-component type="Twoinlove.Components.Baloney" name="baloney" prop:kind="card"></anvil-component>
        </div>
      </div>''')
FILES["Pages/Cards/__init__.py"] = r'''from anvil import *
import random

from ._anvil_designer import CardsTemplate
from ... import router, state, yb


class Cards(CardsTemplate):
    """#cards, #cards/<deck>: one card at a time from a deck (back, next, shuffle), with {partner} filled in."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        decks = yb.decks()
        want = list(args)[0] if args else decks[0]["id"]
        d = yb.deck(want) or yb.deck(decks[0]["id"])
        self.d = d
        self.page_title = d["name"] + " cards"
        self.chips_panel.items = [{"href": router.href("cards", x["id"]), "label": x["name"], "on": x["id"] == d["id"]}
                                  for x in decks]
        self.deck_line.text = d["line"]
        self.order = list(range(len(d["cards"])))
        self.i = 0
        state.live(self.text)
        self._draw()

    def _draw(self):
        n = self.order[self.i]
        self.deck_name.text = self.d["name"]
        self.text.text = yb.fill(self.d["cards"][n])
        self.pos.text = "%d of %d" % (self.i + 1, len(self.order))
        self.prev_button.enabled = self.i > 0
        self.baloney.ref = "%s:%d" % (self.d["id"], n)
        self.baloney.title = "%s deck, card %d" % (self.d["name"], n + 1)
        self.card.classes["flip"] = not self.card.classes.get("flip", False) if hasattr(self.card.classes, "get") else True

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        self.i = (self.i + 1) % len(self.order)
        self._draw()

    @handle("prev_button", "click")
    def prev_button_click(self, **event_args):
        if self.i > 0:
            self.i -= 1
            self._draw()

    @handle("shuffle_button", "click")
    def shuffle_button_click(self, **event_args):
        random.shuffle(self.order)
        self.i = 0
        self._draw()
        state.toast("Shuffled", "ok")
'''

# ============================================================================================ Boxes
FILES["Pages/Boxes/form_template.html"] = page(r'''      <div class="bx-head">
        <div>
          <h1>The Box Room</h1>
          <p class="bx-motto">There's no undo for the past. But there are boxes to put it away.</p>
          <p class="muted">Old hurts that keep coming back in every fight wear a relationship down. Here you name one, say it fully once, keep what it taught you, and agree how it's allowed back out. Then you seal it.</p>
          <div class="ui-row">
            <anvil-component type="Button" name="pack_button" prop:text="Pack a box" prop:role='["btn", "btn-primary", "btn-lg", "ic-box"]'></anvil-component>
            <a class="ui-btn lg" anvil:name="signup_link" href="#auth/signup">Sign up to pack a box <i class="ic ic-arrow"></i></a>
            <a class="ui-btn ghost" href="#tool/the-box">How the box ritual works</a>
          </div>
        </div>
        <ol class="bx-steps">
          <li><b>Name it.</b> A short label, so you can refer to it without reliving it.</li>
          <li><b>Say it once, fully.</b> What happened and how it felt.</li>
          <li><b>Keep the lesson.</b> What you both do differently now.</li>
          <li><b>Choose a lid rule.</b> Together by appointment, at the weekly check-in, with a counsellor, or sealed for good.</li>
          <li><b>Seal it.</b> It doesn't get pulled out mid-fight any more.</li>
        </ol>
      </div>

      <section anvil:name="member_part">
        <div class="ui-row between bx-shelf-head">
          <h2>Your shelf</h2>
          <anvil-component type="Label" name="count" prop:role='["fine-print"]'></anvil-component>
        </div>
        <anvil-component type="RepeatingPanel" name="boxes_panel" prop:item_template="Twoinlove.Items.BoxCard" prop:role='["box-shelf"]'></anvil-component>
        <div class="ui-empty" anvil:name="empty">
          <i class="ic ic-box"></i>
          <h2>An empty shelf</h2>
          <p>Is there one old thing that keeps coming back? Pack it. Or see an example first.</p>
          <anvil-component type="Button" name="example_button" prop:text="Show me an example box" prop:role='["btn"]'></anvil-component>
        </div>
      </section>

      <section anvil:name="guest_part" class="bx-guest">
        <div class="bx-sample" aria-hidden="true">
          <div class="yb-box-art c-rose sealed"><span class="lid"></span><span class="body"></span><span class="latch"></span><span class="ribbon"></span></div>
          <div class="yb-box-art c-lilac"><span class="lid"></span><span class="body"></span><span class="latch"></span><span class="ribbon"></span></div>
          <div class="yb-box-art c-plum sealed"><span class="lid"></span><span class="body"></span><span class="latch"></span><span class="ribbon"></span></div>
        </div>
        <p class="muted">Boxes are private: only you see them, so the Box Room needs an account.</p>
      </section>

      <section class="bx-rules">
        <h2>Fair rules for boxes</h2>
        <div role="list"><anvil-component type="RepeatingPanel" name="rules_panel" prop:item_template="Twoinlove.Items.Li" prop:role='["li-list"]'></anvil-component></div>
        <anvil-component type="Twoinlove.Components.Baloney" name="baloney" prop:kind="box" prop:ref="ritual" prop:title="The Box Room ritual"></anvil-component>
      </section>''')
FILES["Pages/Boxes/__init__.py"] = r'''from anvil import *
import anvil.server

from ._anvil_designer import BoxesTemplate
from ... import router, state

RULES = [
    "A box is for something that's over. If it's still happening, it's a knot to work on, not a box to close.",
    "Never box fear, threats or force. That's a safety matter: see the Safety page.",
    "Sealing isn't pretending it didn't happen. It means it was heard, and it stops being a weapon.",
    "Both of you can pack boxes. Neither of you packs one for the other.",
    "Opening a box on purpose is allowed. The lid rule says when and how, so it's a choice, not an ambush.",
    "Letting a box go is the last step, and only when you're both ready.",
]


class Boxes(BoxesTemplate):
    """#boxes, the Box Room: members pack, seal, open on purpose and let go of boxes (BoxRoom.py, private).
    Visitors see how it works and a sample shelf."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        me = state.me()
        self.member_part.visible = bool(me)
        self.guest_part.visible = not me
        self.pack_button.visible = bool(me)
        self.signup_link.visible = not me
        self.rules_panel.items = [{"text": r} for r in RULES]
        self.boxes_panel.add_event_handler("x-changed", self._load)
        if me:
            self._load()

    def _load(self, **event_args):
        d = anvil.server.call("boxes_list")
        self.boxes_panel.items = d["boxes"]
        self.empty.visible = not d["boxes"]
        self.count.text = "%d sealed · %d packed" % (d["sealed"], d["packed"])

    @handle("pack_button", "click")
    def pack_button_click(self, **event_args):
        from ...Dialogs.BoxDialog import BoxDialog
        if alert(BoxDialog(), buttons=[], role="app-dialog", large=True):
            state.toast("Packed. Seal it when you're ready.", "ok")
            self._load()

    @handle("example_button", "click")
    def example_button_click(self, **event_args):
        if state.call("box_example"):
            self._load()
'''

# ============================================================================================ Plan
FILES["Pages/Plan/form_template.html"] = page(r'''      <div class="pl-head">
        <div>
          <h1>Your grow plan</h1>
          <p class="muted">A few small things, done every week, grow more than one big talk. Tick each one the week you do it; every heart adds a leaf.</p>
          <a class="ui-btn" href="#tools"><i class="ic ic-plus"></i>Add a tool</a>
        </div>
        <anvil-component type="Twoinlove.Components.Vine" name="vine" prop:level="0"></anvil-component>
      </div>
      <anvil-component type="Label" name="week_line" prop:role='["fine-print"]'></anvil-component>
      <anvil-component type="RepeatingPanel" name="plan_panel" prop:item_template="Twoinlove.Items.PlanRow" prop:role='["plan-list"]'></anvil-component>
      <section anvil:name="empty" class="pl-empty">
        <h2>Start with one or two</h2>
        <p class="muted">These are good first tools: small, weekly, and they work for most couples.</p>
        <anvil-component type="RepeatingPanel" name="suggest_panel" prop:item_template="Twoinlove.Items.Card" prop:role='["card-grid", "two"]'></anvil-component>
      </section>''')
FILES["Pages/Plan/__init__.py"] = r'''from anvil import *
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
        items = []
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
        ticks = sum(len([w for w in p["weeks"] if w["on"]]) for p in self.items)
        self.vine.level = min(11, ticks)
        this = len([p for p in self.items if p["this_week"]])
        self.week_line.text = ("This week: %d of %d done." % (this, len(self.items))) if self.items else ""

    def _changed(self, item=None, **event_args):
        if item is None:
            self._load()
            return
        self.items = [item if p["id"] == item["id"] else p for p in self.items]
        self._vine()
'''

# ============================================================================================ Safety
FILES["Pages/Safety/form_template.html"] = page(r'''      <div class="ui-narrow sf">
        <div class="sf-exit">
          <anvil-component type="Button" name="exit_button" prop:text="Quick exit" prop:role='["btn", "btn-danger", "btn-solid", "ic-exit"]' prop:tooltip="Leave this page now (goes to a weather search)"></anvil-component>
          <span class="small muted">Leaves at once and replaces this page in your history.</span>
        </div>
        <h1>Safety and help</h1>
        <p class="lead-p">Most of Twoinlove is about knots two people can untangle together. This page is for when it's something else: fear, threats, force or control. That isn't a communication problem, and it isn't your fault.</p>
        <div class="sf-now" role="note"><i class="ic ic-phone" aria-hidden="true"></i><div><b>In danger right now?</b> Call your local emergency number: 911 in North America, 112 in Europe, 999 in the UK, 000 in Australia.</div></div>

        <section class="kt-sec">
          <h2>Talk to someone, confidentially</h2>
          <anvil-component type="RepeatingPanel" name="lines_panel" prop:item_template="Twoinlove.Items.HelpLine" prop:role='["help-grid"]'></anvil-component>
          <p class="small muted">Numbers checked December 2026. Services can change: findahelpline.com always has the current ones for your country.</p>
        </section>
        <section class="kt-sec">
          <h2>Signs it's more than a knot</h2>
          <div role="list"><anvil-component type="RepeatingPanel" name="signs_panel" prop:item_template="Twoinlove.Items.Li" prop:role='["li-list"]'></anvil-component></div>
          <p><a href="#knot/controlling">Control and coercion</a> · <a href="#knot/abuse">Abuse</a> · <a href="#check/safety">Is it a knot or a red flag? (a private check)</a></p>
        </section>
        <section class="kt-pro">
          <h2>Why not couples therapy first?</h2>
          <p>When one partner is afraid of the other, joint sessions can put the frightened partner at risk: what they say in the room can be punished at home. Domestic-violence services and most couples therapists advise individual support first, from someone trained in abuse. Couples work comes later, if ever, and only when it's safe.</p>
        </section>
        <section class="kt-sec">
          <h2>Leave no trace</h2>
          <p class="muted">Twoinlove keeps check-up answers for guests only in this browser, and the safety check is never saved anywhere. If someone checks your phone or computer, use a private window, and clear this site's data in your browser settings afterwards.</p>
        </section>
      </div>''')
FILES["Pages/Safety/__init__.py"] = r'''from anvil import *
from anvil.js import window

from ._anvil_designer import SafetyTemplate
from ... import yb

LINES = [
    {"where": "United States", "name": "National Domestic Violence Hotline", "how": "1-800-799-7233",
     "href": "tel:18007997233", "note": "24/7. Or text START to 88788, or chat at thehotline.org."},
    {"where": "Canada", "name": "ShelterSafe: find a shelter or line near you", "how": "sheltersafe.ca",
     "href": "https://www.sheltersafe.ca", "note": "Maps every province's services."},
    {"where": "Québec", "name": "SOS violence conjugale", "how": "1-800-363-9010", "href": "tel:18003639010",
     "note": "24/7, free, in French and English."},
    {"where": "United Kingdom", "name": "National Domestic Abuse Helpline (Refuge)", "how": "0808 2000 247",
     "href": "tel:08082000247", "note": "24/7, free."},
    {"where": "United Kingdom", "name": "Men's Advice Line (Respect)", "how": "0808 801 0327", "href": "tel:08088010327",
     "note": "For men experiencing abuse."},
    {"where": "United Kingdom", "name": "Galop, LGBT+ domestic abuse helpline", "how": "0800 999 5428",
     "href": "tel:08009995428", "note": ""},
    {"where": "Australia", "name": "1800RESPECT", "how": "1800 737 732", "href": "tel:1800737732", "note": "24/7."},
    {"where": "France", "name": "Violences Femmes Info", "how": "3919", "href": "tel:3919", "note": "24/7, free."},
    {"where": "Latvia", "name": "Victim support helpline", "how": "116006", "href": "tel:116006", "note": ""},
    {"where": "Anywhere", "name": "Find a Helpline: free lines in 130+ countries", "how": "findahelpline.com",
     "href": "https://findahelpline.com", "note": ""},
]


class Safety(SafetyTemplate):
    """#safety: quick exit, emergency numbers, help lines by country, the signs (from the controlling + abuse knots),
    why couples therapy isn't the first step, and leaving no trace."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.lines_panel.items = LINES
        signs = []
        for kid in ("controlling", "abuse"):
            k = yb.knot(kid)
            if k:
                signs += k["signs"][:4]
        self.signs_panel.items = [{"text": s} for s in signs]

    @handle("exit_button", "click")
    def exit_button_click(self, **event_args):
        window.YB.quickExit()
'''


def main():
    for rel, text in FILES.items():
        path = os.path.join(ROOT, "client_code", *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(text.encode("utf-8"))
    print("wrote %d files" % len(FILES))


if __name__ == "__main__":
    sys.exit(main())
