from anvil import *

from ._anvil_designer import ProfileTemplate
from ... import auth, router, state, yb


class Profile(ProfileTemplate):
    """#profile: your name, your partner's name (scripts and cards), light/dark, a password reset link, Privacy & Terms, feedback, sign out."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self._show_me()
        self._show_theme()

    def _show_me(self):
        me = state.me()
        self.initials.text = state.initials(me.get("name"))
        self.name_title.text = me.get("name") or ""
        joined = state.month_year(me.get("joined"))
        self.email_line.text = (me.get("email") or "") + (" · member since " + joined if joined else "")
        self.name_box.text = me.get("name") or ""
        self.partner_box.text = me.get("partner_name") or ""
        self.admin_link.visible = bool(me.get("is_admin"))

    def _show_theme(self):
        t = state.theme()
        for name, el in (("auto", self.theme_auto), ("light", self.theme_light), ("dark", self.theme_dark)):
            el.classes["on"] = name == t

    def theme_click(self, event):
        state.set_theme(event.currentTarget.getAttribute("data-theme-pick"))
        self._show_theme()

    @handle("name_box", "pressed_enter")
    def name_box_pressed_enter(self, **event_args):
        self.save_button_click()

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        name = (self.name_box.text or "").strip()
        if len(name) < 2:
            state.toast("Please tell us your name.", "error")
            return
        r = state.call("update_profile", name)
        if r:
            partner = (self.partner_box.text or "").strip()
            r["me"]["partner_name"] = (state.me() or {}).get("partner_name", "")
            state.set_me(r["me"])
            if partner != r["me"]["partner_name"]:
                yb.set_partner(partner)
            self._show_me()
            state.toast("Saved", "ok")

    @handle("reset_button", "click")
    def reset_button_click(self, **event_args):
        r = auth.reset(state.me()["email"])
        state.toast(r["message"], "ok")

    def feedback_click(self, event):
        state.feedback()

    def delete_click(self, event):
        t = TextBox(placeholder="DELETE")
        state.set_control_attr(t, "aria-label", "Type DELETE to confirm")
        body = ColumnPanel()
        body.add_component(Label(text="Your boxes, grow plan, lesson progress, saved check-ups, notes, good list, sealed answers, "
                                      "evenings, the link with your partner and the account itself are deleted for good. Your partner can't "
                                      "read anything of yours after that, but keeps their own words. Baloney comments you sent stay, without your name. "
                                      "Type DELETE to confirm."))
        body.add_component(t)
        if not alert(body, title="Delete your account?", buttons=[("Keep my account", False), ("Delete everything", True)],
                     role="app-dialog"):
            return
        r = state.call("delete_my_account", t.text or "")
        if r:
            auth.signed_out_locally()
            state.toast("Your account and everything in it is deleted.", "ok")
            router.go("landing")

    def sign_out_click(self, event):
        auth.sign_out()
        state.toast("Signed out. See you soon!")
        router.go("landing")
