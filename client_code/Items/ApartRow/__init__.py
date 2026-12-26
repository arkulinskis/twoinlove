from anvil import *

from ._anvil_designer import ApartRowTemplate
from ... import state, twos


class ApartRow(ApartRowTemplate):
    """One question for two (Apart.py). item = a round + {who}. While it waits, the page only knows your own answer: the
    server doesn't say whether the other one is in. Raises x-changed."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self._draw()

    def _draw(self):
        i = self.item
        waiting, opened, mine = i["state"] == "waiting", i["state"] == "open", i.get("mine")
        self.question.text = i["question"]
        state.heading(self.question, 3)
        self.box.classes.update({"open": opened, "gone": i["state"] == "skipped"})
        self.env_me.classes["in"] = bool(mine)
        self.env_you.classes["in"] = opened
        self.write_part.visible, self.open_part.visible = waiting, opened
        if waiting:
            self.status.text = ("Your envelope is closed. Both open together, when both are in. We don't show how far %s is, so nobody has to hurry." % i["who"]
                                if mine else "%s, %s. Answer when it suits you, or not at all." % ("On the table since", state.short_date(i["day"])))
            self.text_box.text = mine or ""
            state.set_control_attr(self.text_box, "aria-label", "Your answer to: " + i["question"])
            self.send_button.text = "Change my answer" if mine else "Close the envelope"
            self.withdraw_button.visible = bool(mine)
        elif opened:
            self.status.text = "Open for both of you."
            self.me_name.text, self.you_name.text = "You", i["who"]
            self.mine.text = "You took this back. %s may have read it before." % i["who"] if i.get("mine_back") else mine
            self.theirs.text = i["theirs"] if i.get("theirs") is not None else "Taken back."
            self.back_button.visible = not i.get("mine_back")
        else:
            self.status.text = "Put away. Neither answer was opened."

    def _apply(self, r):
        if r:
            who = self.item["who"]
            self.item.update({"theirs": None, "mine_back": False})
            self.item.update(r["round"], who=who)
            self._draw()
            self.parent.raise_event("x-changed")
        return r

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        text = (self.text_box.text or "").strip()
        if len(text) < 2:
            state.toast("Write a few words first.", "error")
            return
        if twos.ask_share(text, self.item["who"], later=True):
            r = self._apply(state.call("apart_answer", self.item["id"], text, True))
            if r:
                state.toast("Both envelopes are open." if r["round"]["state"] == "open" else "Closed. Nobody can read it yet.", "ok")

    @handle("withdraw_button", "click")
    def withdraw_button_click(self, **event_args):
        r = self._apply(state.call("apart_withdraw", self.item["id"]))
        if r:
            state.toast("Taken out and deleted." if not r["opened"] else "It had just opened. Taken back now.", "ok")

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        if confirm("%s can't read it any more after this, but may have read it already." % self.item["who"], title="Take your answer back?",
                   buttons=[("Leave it", False), ("Take it back", True)], role="app-dialog"):
            self._apply(state.call("apart_withdraw", self.item["id"]))

    @handle("skip_button", "click")
    def skip_button_click(self, **event_args):
        if confirm("It goes away for both of you, and nothing written so far is opened. We don't say who put it away.", title="Put this question away?",
                   buttons=[("Keep it", False), ("Put it away", True)], role="app-dialog"):
            self._apply(state.call("apart_skip", self.item["id"]))
