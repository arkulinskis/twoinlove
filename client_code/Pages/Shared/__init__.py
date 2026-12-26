from anvil import *
import anvil.server
from anvil.js import window

from ._anvil_designer import SharedTemplate
from ... import router, state, twos

DAY_NAMES = {"MO": "Monday", "TU": "Tuesday", "WE": "Wednesday", "TH": "Thursday", "FR": "Friday", "SA": "Saturday", "SU": "Sunday"}


class Shared(SharedTemplate):
    """#shared: linking two accounts by a one-time code both sides accept, the complete list of what the partner can read
    now (Couple.visible_from, the one rule on the server), notes, and ending the link. #link opens the same page.
    Private notes stay hidden until asked for: someone may be reading over a shoulder."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.link_error.visible = False
        self.code = ""
        self.show_notes = False
        for p in (self.seen_panel, self.theirs_panel, self.notes_panel):
            p.add_event_handler("x-changed", self._load)
        self._load()

    def _load(self, **event_args):
        d = anvil.server.call("couple_view")
        self.d, s = d, d["state"]
        linked, pending, who = s["linked"], s["pending"], s["who"]
        self.partner = s["partner"] or "Your partner"
        self.lead.text = ("Linked with %s since %s. This page is the whole truth: if it isn't listed here, they can't see it." % (self.partner, state.short_date(s["since"]))
                          if linked else "Nothing at all. You aren't linked with anyone, so everything here is yours alone.")
        self.link_part.visible = not linked
        self.seen_part.visible = self.end_part.visible = linked
        self.none_part.visible = not linked and pending is None
        self.code_part.visible, self.answer_part.visible, self.asked_part.visible = pending == "code", pending == "asked", pending == "answer"  # server: "asked" = I said yes, "answer" = I have to
        self.dom_nodes["code"].textContent = self.code or "Made earlier"
        self.dom_nodes["code_note"].textContent = ("Works once, for 24 hours. Your partner opens Twoinlove in their own account, goes to this page and types it in. Then you both say yes."
                                                   if self.code else "We show a code only once. If you lost it, throw this one away and make a new one.")
        self.copy_button.visible = bool(self.code)
        self.answer_text.text = "You said yes to %s. They see that on this page and have to agree too. Until then nothing is linked." % who
        self.asked_text.text = "%s typed in your code and said yes. If that is who you gave it to, you can link now. If not, say no: nothing was shown to them except your name." % who
        self.who.setup(linked, self.partner)
        self.dom_nodes["my_name"].textContent = d["my_name"]
        mine, theirs = [dict(i, mine=True) for i in d["from_me"]], [dict(i, mine=False) for i in d["from_partner"]]
        self.seen_panel.items, self.theirs_panel.items = mine, theirs
        self.seen_none.visible, self.theirs_none.visible = not mine, not theirs
        self.dom_nodes["seen_h"].textContent = "Everything %s can read right now" % self.partner
        self.dom_nodes["theirs_h"].textContent = "What %s shares with you" % self.partner
        self.days_line.text = ("The evenings you both picked: %s." % ", ".join(DAY_NAMES[x] for x in d["days"])) if d["days"] else ""
        self.days_line.visible = bool(d["days"])
        self._notes()

    def _notes(self):
        self.notes_part.visible = self.show_notes
        self.show_button.text = "Hide my notes" if self.show_notes else "Show my private notes"
        if self.show_notes:
            n = [i for i in anvil.server.call("notes_mine", None)["items"] if i["kind"] in ("note", "thanks")]
            self.notes_panel.items = [dict(i, who=self.partner) for i in n]
            self.notes_none.visible = not n

    @handle("show_button", "click")
    def show_button_click(self, **event_args):
        self.show_notes = not self.show_notes
        self._notes()

    # ---- linking
    def _fail(self, r):
        self.link_error.visible = r.get("ok") is False
        self.link_error.text = r.get("error") or ""
        return r.get("ok") is False

    @handle("make_button", "click")
    def make_button_click(self, **event_args):
        r = anvil.server.call("couple_code")
        if not self._fail(r):
            self.code = r["code"]
            self._load()

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        twos.copy(self.code)

    @handle("use_button", "click")
    def use_button_click(self, **event_args):
        code = (self.code_box.text or "").strip()
        r = anvil.server.call("couple_look", code)
        if self._fail(r):
            return
        if confirm("This code belongs to %s. Say yes only if you got it from them and you want to link. They have to agree as well.\n\nThey will see the name you use here. Nothing you wrote so far is shared." % r["who"],
                   title="Link with %s?" % r["who"], buttons=[("Not now", False), ("Yes, I want to", True)], role="app-dialog"):
            r = anvil.server.call("couple_accept", code)
            if not self._fail(r):
                self._load()

    @handle("code_box", "pressed_enter")
    def code_box_pressed_enter(self, **event_args):
        self.use_button_click()

    @handle("check_button", "click")
    def check_button_click(self, **event_args):
        self._load()
        if self.d["state"]["pending"] == "code":
            state.toast("No answer yet.")

    @handle("check2_button", "click")
    def check2_button_click(self, **event_args):
        self._load()
        if self.d["state"]["pending"] == "asked":
            state.toast("No answer yet.")

    def _cancel(self):
        self._fail(anvil.server.call("couple_cancel"))
        self.code = ""
        self._load()

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self._cancel()

    @handle("cancel2_button", "click")
    def cancel2_button_click(self, **event_args):
        self._cancel()

    def _confirm_link(self, yes):
        r = anvil.server.call("couple_confirm", yes)
        if not self._fail(r):
            self.code = ""
            self._load()
            window.scrollTo(0, 0)
            state.toast("You're linked. Nothing is shared yet." if yes else "Not linked.", "ok")

    @handle("yes_button", "click")
    def yes_button_click(self, **event_args):
        self._confirm_link(True)

    @handle("no_button", "click")
    def no_button_click(self, **event_args):
        self._confirm_link(False)

    @handle("end_button", "click")
    def end_button_click(self, **event_args):
        if confirm("From now on neither of you can read the other's shared lines. Your own words stay with you.", title="End the link?",
                   buttons=[("Keep the link", False), ("End it now", True)], role="app-dialog"):
            if state.call("couple_unlink"):
                self._load()
                window.scrollTo(0, 0)
                state.toast("The link is ended.", "ok")

    @handle("note_button", "click")
    def note_button_click(self, **event_args):
        if len((self.note_box.text or "").strip()) < 2:
            state.toast("Write a few words first.", "error")
            return
        if twos.add("note", self.note_box.text, self.who.shared, self.partner):
            self.note_box.text = ""
            self._load()
