from anvil import *
import random

import anvil.js
import anvil.server
from anvil.js import window

from ._anvil_designer import EveningTemplate
from ... import state, twos, yb

DAY_NAMES = {"MO": "Monday", "TU": "Tuesday", "WE": "Wednesday", "TH": "Thursday", "FR": "Friday", "SA": "Saturday", "SU": "Sunday"}


def today_iso():
    d = anvil.js.new(window.Date)
    return "%d-%02d-%02d" % (d.getFullYear(), d.getMonth() + 1, d.getDate())


class Evening(EveningTemplate):
    """#evening: ten minutes with four parts, days of your own choice, a calendar file. Guests can use all but saving.
    No reminders, no streaks, nothing about missed evenings, and a partner only learns the days you both picked."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.buttons = twos.nodes(self.dom_nodes["days"], "button")
        self.days, self.both, self.had, self.linked, self.partner = [], [], [], False, ""
        t = yb.today() or {}
        self._parts(t.get("text") or "What was the best moment of your day?")
        me = state.me()
        self.member_part.visible = self.save_button.visible = bool(me)
        if me:
            self._fill(anvil.server.call("evening_get"))
        else:
            self._fill({"days": ["TU", "SU"], "time": "20:30", "linked": False, "partner": "", "both": [], "had": []})
        self.long_part.visible = False
        x = twos.extras()
        self.long_open.visible, self.long_offer.visible = False, False
        if x["all"] and x["ready"]:
            r = state.call("evenings_long")
            if r:
                self.long = r["evenings"]
                self.long_pick.items = [(e["name"], n) for n, e in enumerate(self.long)]
                self.long_part.visible = self.long_open.visible = True
                self._long()
        elif x["on_sale"]:
            self.long_part.visible = self.long_offer.visible = True

    def _parts(self, question):
        self.parts_panel.items = [
            {"mins": "1 min", "name": "Arrive", "text": "Phones away. Sit where you can see each other. No news, no lists."},
            {"mins": "6 min", "name": "One question, three minutes each", "text": yb.fill(question) + " One talks, the other only listens. Then swap."},
            {"mins": "2 min", "name": "One thank-you each", "text": "Something small from this week, and what it did for you."},
            {"mins": "1 min", "name": "Tomorrow", "text": "Each says one thing that would make tomorrow easier. That's it, you're done."}]

    def _fill(self, d):
        self.days, self.both, self.had = list(d["days"]), list(d["both"]), list(d["had"])
        self.linked, self.partner = d["linked"], d["partner"]
        self.dom_nodes["time"].value = d["time"]
        self.who.setup(d["linked"], d["partner"])
        self._draw()

    def _draw(self):
        for b in self.buttons:
            on = str(b.getAttribute("data-day")) in self.days
            b.setAttribute("aria-pressed", "true" if on else "false")
        if self.linked:
            self.both_line.text = ("Days you both picked: %s." % ", ".join(DAY_NAMES[d] for d in self.both)) if self.both else \
                "No day in common yet. %s only sees the days you both picked." % self.partner
        self.both_line.visible = self.linked
        self.ics_button.enabled = bool(self.days)
        done = today_iso() in self.had
        self.had_button.text = "Ticked for today" if done else "We had our evening today"
        self.had_line.text = ("%s ticked so far. Only you see this." % state.plural(len(self.had), "evening")) if self.had else ""

    def day_click(self, event):
        d = str(event.currentTarget.getAttribute("data-day"))
        self.days = [x for x in DAY_NAMES if (x in self.days) != (x == d)]
        self._draw()

    @handle("other_button", "click")
    def other_button_click(self, **event_args):
        deck = yb.deck(random.choice(yb.decks())["id"])
        self._parts(random.choice(deck["cards"]))

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        r = state.call("evening_save", self.days, str(self.dom_nodes["time"].value or ""))
        if r:
            thanks = self.thanks_box.text
            self._fill(r)
            self.thanks_box.text = thanks
            state.toast("Saved.", "ok")

    @handle("ics_button", "click")
    def ics_button_click(self, **event_args):
        twos.ics(days=self.both or self.days, time=str(self.dom_nodes["time"].value or "20:30"), minutes=10, title="Ten minutes")

    @handle("thanks_button", "click")
    def thanks_button_click(self, **event_args):
        if len((self.thanks_box.text or "").strip()) < 2:
            state.toast("Write a few words first.", "error")
            return
        if twos.add("thanks", self.thanks_box.text, self.who.shared, self.partner or "your partner"):
            self.thanks_box.text = ""

    @handle("had_button", "click")
    def had_button_click(self, **event_args):
        day = today_iso()
        r = state.call("evening_had", day, day not in self.had)
        if r:
            self.had = list(r["had"])
            self._draw()

    @handle("long_pick", "change")
    def long_pick_change(self, **event_args):
        self._long()

    def _long(self):
        e = self.long[self.long_pick.selected_value or 0]
        self.long_panel.items = [{"mins": "5 min", "name": "Begin", "text": e["start"]}] + \
            [{"mins": "10 min", "name": "Question %d" % (n + 1), "text": q} for n, q in enumerate(e["questions"])] + \
            [{"mins": "5 min", "name": "Finish", "text": e["end"]}]
