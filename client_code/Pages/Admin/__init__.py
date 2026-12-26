import json

from anvil import *
from anvil.js import window

from ._anvil_designer import AdminTemplate
from ... import state, yb

TABS = ["overview", "baloney", "feedback", "users", "reviews", "pack", "demo"]
PAGES = [("Pause for arguments", "page/pause"), ("Repair drafts", "page/draft"), ("Is this safe for you?", "page/safe-check"),
         ("Finding a therapist", "page/therapist"), ("Answer apart", "page/apart")]


class Admin(AdminTemplate):
    """#admin/<tab>: overview numbers, the old feedback inbox, users (admin / active switches) and the demo data.
    Each tab is its own address, so the browser's back button works."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.tab = args[0] if args and args[0] in TABS else "overview"
        self._filter = "new"
        self._bfilter = "new"
        parts = {"overview": self.overview_part, "baloney": self.baloney_part, "feedback": self.feedback_part,
                 "users": self.users_part, "reviews": self.reviews_part, "pack": self.pack_part, "demo": self.demo_part}
        tabs = {"overview": self.tab_overview, "baloney": self.tab_baloney, "feedback": self.tab_feedback,
                "users": self.tab_users, "reviews": self.tab_reviews, "pack": self.tab_pack, "demo": self.tab_demo}
        for name in TABS:
            parts[name].visible = name == self.tab
            tabs[name].classes["on"] = name == self.tab
        self.feedback_panel.add_event_handler("x-changed", self._feedback_changed)
        self.baloney_panel.add_event_handler("x-changed", self._baloney_changed)
        getattr(self, "_" + self.tab)()

    # ---- overview
    def _overview(self):
        d = state.call("admin_overview")
        self.s_users.text, self.s_admins.text = str(d["users"]), str(d["admins"])
        self.s_admins_label.text = "admin" if d["admins"] == 1 else "admins"
        self.s_feedback.text = str(d["feedback_new"])
        self.s_baloney.text, self.s_boxes.text = str(d["baloney_new"]), str(d["boxes"])
        self.demo_line.text = "Demo data is %s (%d demo people). Manage it in the Demo data tab." % (
            d["demo"]["state"], d["demo"]["counts"].get("users", 0))

    # ---- baloney
    def _baloney(self):
        d = state.call("admin_baloney", None)
        items = [i for i in d["items"] if self._bfilter == "all" or i["status"] == self._bfilter]
        self.baloney_panel.items = items
        self.no_baloney.visible = not items
        labels = {"new": "New", "heard": "Heard", "fixed": "Fixed", "all": "All"}
        for key, el in (("new", self.b_new), ("heard", self.b_heard), ("fixed", self.b_fixed), ("all", self.b_all)):
            n = d["total"] if key == "all" else d["counts"].get(key, 0)
            el.text = "%s (%d)" % (labels[key], n)
            el.role = ["seg", "on"] if key == self._bfilter else ["seg"]
        top = d["top"][:4]
        self.top_line.text = ("Most called: " + "; ".join("%s (%d)" % (t["title"], t["n"]) for t in top)) if top else ""

    def _set_bfilter(self, value):
        self._bfilter = value
        self._baloney()

    def _baloney_changed(self, **event_args):
        self._baloney()

    @handle("b_new", "click")
    def b_new_click(self, **event_args):
        self._set_bfilter("new")

    @handle("b_heard", "click")
    def b_heard_click(self, **event_args):
        self._set_bfilter("heard")

    @handle("b_fixed", "click")
    def b_fixed_click(self, **event_args):
        self._set_bfilter("fixed")

    @handle("b_all", "click")
    def b_all_click(self, **event_args):
        self._set_bfilter("all")

    # ---- feedback
    def _feedback(self):
        d = state.call("list_feedback", None)
        self._fb = d
        items = [i for i in d["items"] if self._filter == "all" or i["status"] == self._filter]
        self.feedback_panel.items = items
        self.no_feedback.visible = not items
        labels = {"new": "New", "read": "Read", "done": "Done", "all": "All"}
        for key, el in (("new", self.f_new), ("read", self.f_read), ("done", self.f_done), ("all", self.f_all)):
            n = len(d["items"]) if key == "all" else d["counts"].get(key, 0)
            el.text = "%s (%d)" % (labels[key], n)
            el.role = ["seg", "on"] if key == self._filter else ["seg"]

    def _set_filter(self, value):
        self._filter = value
        self._feedback()

    @handle("lifetime_button", "click")
    def lifetime_button_click(self, **event_args):
        from ...Dialogs.LifetimeSales import LifetimeSales
        alert(LifetimeSales(), buttons=[], role="app-dialog", large=True)

    @handle("items_button", "click")
    def items_button_click(self, **event_args):
        from ...Dialogs.ItemSales import ItemSales
        alert(ItemSales(), buttons=[], role="app-dialog", large=True)

    # ---- reviews by a licensed professional (Reviews.py)
    def _reviews(self):
        self.r_ref.items = [("Tool: " + t["name"], "tool/" + t["id"]) for t in yb.tools()] + [("Page: " + n, r) for n, r in PAGES]
        self.reviews_panel.set_event_handler("x-open", self._open_review)
        self._load_reviews()

    def _load_reviews(self):
        self.reviews = state.call("admin_reviews")["items"]
        labels = {r: n for n, r in self.r_ref.items}
        self.reviews_panel.items = [dict(v, label=labels.get(k, k)) for k, v in self.reviews.items()]
        self.r_none.visible = not self.reviews
        self.r_ref_change()

    def _open_review(self, ref, **event_args):
        self.r_ref.selected_value = ref
        self.r_ref_change()

    @handle("r_ref", "change")
    def r_ref_change(self, **event_args):
        v = self.reviews.get(self.r_ref.selected_value) or {}
        for box, k in ((self.r_name, "name"), (self.r_title, "title"), (self.r_licence, "licence"), (self.r_on, "reviewed_on"), (self.r_what, "what")):
            box.text = v.get(k) or ""
        self.r_show.checked = bool(v.get("published"))
        self.r_delete.visible = bool(v)

    @handle("r_save", "click")
    def r_save_click(self, **event_args):
        values = {"name": self.r_name.text, "title": self.r_title.text, "licence": self.r_licence.text, "reviewed_on": self.r_on.text, "what": self.r_what.text}
        if state.call("admin_review_save", self.r_ref.selected_value, values, bool(self.r_show.checked)):
            state.toast("Saved. It shows on its page now." if self.r_show.checked else "Saved, not shown.", "ok")
            self._load_reviews()

    @handle("r_delete", "click")
    def r_delete_click(self, **event_args):
        if confirm("It disappears from the app as well.", title="Delete this review?", buttons=[("Keep it", False), ("Delete", True)], role="app-dialog"):
            if state.call("admin_review_delete", self.r_ref.selected_value):
                self._load_reviews()

    @handle("pack_a4", "click")
    def pack_a4_click(self, **event_args):
        window.TW.printReview(False, "a4")

    @handle("pack_letter", "click")
    def pack_letter_click(self, **event_args):
        window.TW.printReview(False, "letter")

    # ---- the paid texts (Extras.py)
    def _pack(self, d=None):
        d = d or state.call("admin_pack")
        self.pack_line.text = ("Loaded on %s. First card: \"%s\" %s" % (state.short_date(d["updated"]), d["first"], "On sale." if d["gate"] else
                               "Not on sale yet: add the App Secret stripe_secret_key.")) if d["ready"] else "Not loaded yet."

    @handle("pack_file", "change")
    def pack_file_change(self, file, **event_args):
        if file is None:
            return
        try:
            data = json.loads(file.get_bytes().decode("utf-8"))
        except ValueError:
            state.toast("That isn't a pack file (it should be JSON).", "error")
            return
        finally:
            self.pack_file.clear()
        r = state.call("admin_pack_import", data)
        if r:
            self._pack(r)
            state.toast("The paid texts are loaded.", "ok")

    @handle("f_new", "click")
    def f_new_click(self, **event_args):
        self._set_filter("new")

    @handle("f_read", "click")
    def f_read_click(self, **event_args):
        self._set_filter("read")

    @handle("f_done", "click")
    def f_done_click(self, **event_args):
        self._set_filter("done")

    @handle("f_all", "click")
    def f_all_click(self, **event_args):
        self._set_filter("all")

    def _feedback_changed(self, **event_args):
        self._feedback()

    # ---- users
    def _users(self, query=None):
        d = state.call("list_users", query or None)
        self.users_panel.items = d["users"]
        self.users_count.text = state.plural(d["total"], "person", "people")

    @handle("search_box", "pressed_enter")
    def search_box_pressed_enter(self, **event_args):
        self._users(self.search_box.text)

    @handle("search_button", "click")
    def search_button_click(self, **event_args):
        self._users(self.search_box.text)

    # ---- demo data
    def _demo(self):
        d = state.call("admin_overview")["demo"]
        counts = ", ".join("%s %s" % (v, k) for k, v in d["counts"].items())
        self.demo_status.text = "Status: %s · %s" % (d["state"], counts)
        self.demo_load_button.text = "Reload demo data" if d["state"] == "loaded" else "Load demo data"

    @handle("demo_load_button", "click")
    def demo_load_button_click(self, **event_args):
        if confirm("Demo people and content are added (any old demo rows are replaced).", title="Load the demo data?",
                   buttons=[("Cancel", False), ("Load", True)], role="app-dialog"):
            if state.call("demo_load"):
                state.toast("Done", "ok")
                self._demo()

    @handle("demo_remove_button", "click")
    def demo_remove_button_click(self, **event_args):
        if confirm("Every demo row is deleted. Real data stays.", title="Remove the demo data?",
                   buttons=[("Cancel", False), ("Remove", True)], role="app-dialog"):
            if state.call("demo_remove"):
                state.toast("Done", "ok")
                self._demo()
