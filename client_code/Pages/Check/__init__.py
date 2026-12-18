from anvil import *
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
            v = int(a["v"] or 0)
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
            rows: list = []
            for k, d in c["dims"].items():
                v = scores.get(k, 0)
                rows.append({"key": k, "name": d["name"], "value": v, "tone": "plain" if neutral else tone(v),
                             "text": d["high" if v >= 60 else "low"]})
            if neutral:
                rows.sort(key=lambda r: -int(r["value"]))
                top = rows[:2]
                self.headline.text = "Most like you: " + " and ".join(r["name"] for r in top)
                self.summary.text = "Higher bars are the moves or needs that show up most for you. Neither end is better; knowing them is the point."
            else:
                rows.sort(key=lambda r: r["value"])
                top = rows[:2]
                avg = int(sum([int(r["value"]) for r in rows]) / max(1, len(rows)))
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
