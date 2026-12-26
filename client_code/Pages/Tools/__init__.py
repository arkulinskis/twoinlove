from anvil import *

from ._anvil_designer import ToolsTemplate
from ... import router, state, yb

NOW = [
    ("pause", "Pause this argument", "A break with a time to come back. Only this device knows.", "pause"),
    ("draft", "Repair drafts", "Put a hurt sentence in calmer words, your own.", "edit"),
    ("evening", "Ten-minute evening", "Four small parts, on days you choose.", "clock"),
    ("apart", "Answer apart, open together", "One question, two sealed answers.", "mail"),
    ("good", "Our good list", "Good things on paper for a hard week.", "heart"),
    ("deck", "Printable cards", "Cut, fold, and leave the phone in the hall.", "print"),
    ("therapist", "Finding a therapist", "Registers, prices with sources, what to ask.", "search"),
    ("check/safety", "Is this safe for you?", "A private list. Never saved, never sent.", "shield"),
]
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
        self.now_part.visible = self.all_head.visible = not cat
        self.now_panel.items = [{"href": "#" + p, "name": n, "line": x, "icon": i} for p, n, x, i in NOW]
        self.result_line.text = state.plural(len(ts), "tool") + ((" in " + yb.cat_name(cat)) if cat else "")
