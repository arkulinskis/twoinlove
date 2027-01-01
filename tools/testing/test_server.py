"""Server tests against the strict mock of Anvil (tools/testing/mock).

    python tools/testing/test_server.py          -> prints ALL OK, or the first failure

call(name, ...) runs a server function the way the browser does: by name, with require_user enforced,
and the reply must be JSON (a datetime or a row in a reply fails here, like it would break the page).
Add tests for every new server function: the happy path, bad input, and someone who isn't allowed.
"""
import datetime as dt
import importlib
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
_tmp = pathlib.Path(tempfile.mkdtemp())
shutil.copytree(PROJECT / "server_code", _tmp / "app")
(_tmp / "app" / "__init__.py").write_text("")
os.environ["ANVIL_APP_YAML"] = str(PROJECT / "anvil.yaml")  # the mock's tables follow the app's own schema
sys.path[:0] = [str(HERE / "mock"), str(_tmp)]
import anvil.server  # noqa: E402
import anvil.users  # noqa: E402
import anvil.secrets  # noqa: E402
anvil.secrets.SECRETS["admin_emails"] = "admin@example.com"  # the App Secret, faked
from anvil.tables import app_tables as T  # noqa: E402

M = {p.stem: importlib.import_module("app." + p.stem) for p in sorted((PROJECT / "server_code").glob("*.py"))}
now = dt.datetime.now(dt.timezone.utc)


def call(name, *args):
    r = anvil.server.call(name, *args)
    json.dumps(r)  # strict: must be JSON-able
    return r


def as_user(row):
    anvil.users.CURRENT[0] = row
    anvil.server.session.use(row.get_id() if row is not None else None)


def denied(name, *args):
    try:
        call(name, *args)
    except anvil.server.PermissionDenied:
        return True
    return False


def ok(r, msg=""):
    assert isinstance(r, dict) and r.get("ok"), (msg, r)
    return r


def bad(r, msg=""):
    assert isinstance(r, dict) and r.get("ok") is False and r.get("error"), (msg, r)
    return r


def person(email, name=None, **kw):
    return T.users.add_row(email=email, enabled=True, signed_up=now, display_name=name, **kw)


# ---------------------------------------------------------------------------------- accounts
admin = person("admin@example.com", "The Admin")
ana = person("ana@example.com", "Ana")
bob = person("bob@example.com")

as_user(None)
assert call("get_me") is None
assert denied("update_profile", "X")
as_user(admin)
assert call("get_me")["is_admin"] is True, "ADMIN_EMAILS become admins on first sign-in"
as_user(ana)
me = call("get_me")
assert me["name"] == "Ana" and me["is_admin"] is False
assert ana["last_seen"] is not None
as_user(bob)
assert call("get_me")["name"] == "Bob", "a name comes from the email when none is set"
bad(call("update_profile", " x "))
assert ok(call("update_profile", "  Bob   Stone "))["me"]["name"] == "Bob Stone"

# ---------------------------------------------------------------------------------- feedback
as_user(None)
bad(call("submit_feedback", "bug", "hi"))
ok(call("submit_feedback", "bug", "The button is broken", "guest@example.com", {"page": "#home", "evil": "x" * 9999}))
fb = T.feedback.search()[0]
assert fb["name"] == "Guest" and fb["email"] == "guest@example.com" and "evil" not in fb["context"] and fb["status"] == "new"
for i in range(4):
    ok(call("submit_feedback", "idea", "Idea number %d" % i))
bad(call("submit_feedback", "idea", "One too many this hour"), "rate limit")
as_user(ana)
ok(call("submit_feedback", "nonsense-kind", "Signed-in feedback"))
assert T.feedback.get(message="Signed-in feedback")["kind"] == "other"
assert denied("list_feedback")
as_user(admin)
lst = call("list_feedback")
assert lst["counts"]["new"] == 6 and len(lst["items"]) == 6
fid = lst["items"][0]["id"]
ok(call("set_feedback_status", fid, "done", "Fixed it"))
assert call("list_feedback", "done")["items"][0]["note"] == "Fixed it"
bad(call("set_feedback_status", fid, "weird"))
bad(call("set_feedback_status", "nope", "done"))
ok(call("delete_feedback", fid))
assert len(call("list_feedback")["items"]) == 5

# ---------------------------------------------------------------------------------- admin
as_user(ana)
for fn, args in [("admin_overview", ()), ("list_users", ()), ("set_admin", (bob.get_id(), True)), ("demo_load", ()), ("demo_remove", ())]:
    assert denied(fn, *args), fn
as_user(admin)
ov = call("admin_overview")
assert ov["users"] == 3 and ov["admins"] == 1 and ov["feedback_new"] == 5
assert len(call("list_users")["users"]) == 3 and len(call("list_users", "bob")["users"]) == 1
ok(call("set_admin", bob.get_id(), True))
assert bob["is_admin"] is True
bad(call("set_admin", admin.get_id(), False), "can't remove your own admin")
ok(call("set_enabled", bob.get_id(), False))
assert bob["enabled"] is False
bad(call("set_enabled", admin.get_id(), False))
ok(call("set_enabled", bob.get_id(), True))
ok(call("set_admin", bob.get_id(), False))
assert bob["is_admin"] is False

# ---------------------------------------------------------------------------------- the Baloney button
as_user(None)
assert ok(call("baloney_count", "tool", "six-second-kiss"))["count"] == 0
bad(call("baloney_count", "nonsense", "x"))
bad(call("baloney_send", "tool", "six-second-kiss", "Kiss", "made-up-reason"))
bad(call("baloney_send", "tool", "six-second-kiss", "Kiss", "other", ""), "'other' needs a comment")
assert ok(call("baloney_send", "tool", "six-second-kiss", "Kiss", "too-simple", "Cute, didn't help"))["count"] == 1
bal = T.baloney.search()[0]
assert bal["user"] is None and bal["status"] == "new" and bal["is_demo"] is False
for i in range(11):
    ok(call("baloney_send", "knot", "money-fights", "Money", "doesnt-fit"))
bad(call("baloney_send", "knot", "money-fights", "Money", "doesnt-fit"), "rate limit")
as_user(ana)
ok(call("baloney_send", "lesson", "bids", "Bids", "assumes", "Not every couple lives together"))
assert T.baloney.get(ref="bids")["user"] == ana
assert denied("admin_baloney") and denied("admin_baloney_set", bal.get_id(), "fixed")
as_user(admin)
ab = call("admin_baloney")
assert ab["counts"]["new"] == 13 and ab["top"][0]["ref"] == "money-fights" and ab["top"][0]["n"] == 11
ok(call("admin_baloney_set", bal.get_id(), "fixed", "Added a harder version"))
assert len(call("admin_baloney", "fixed")["items"]) == 1
bad(call("admin_baloney_set", bal.get_id(), "weird"))
ok(call("admin_baloney_delete", bal.get_id()))
assert call("admin_overview")["baloney_new"] == 12

# ---------------------------------------------------------------------------------- the Box Room (private per member)
as_user(None)
assert denied("boxes_list") and denied("box_save", {"title": "x"})
as_user(ana)
bad(call("box_save", {"title": "x", "what": "Something happened", "lid": "together"}), "label too short")
bad(call("box_save", {"title": "Paris", "what": "Something happened", "lid": "nope"}), "lid rule needed")
box = ok(call("box_save", {"title": "Paris trip", "what": "You left me at the station.", "keep": "Plan together.",
                           "lid": "checkin", "color": "plum"}))["box"]
assert box["color"] == "plum" and not box["sealed"] and box["lid_label"]
bad(call("box_open", box["id"]), "can't open a box that isn't sealed")
ok(call("box_save", {"title": "Paris trip, 2022", "what": "You left me at the station.", "lid": "checkin"}, box["id"]))
assert ok(call("box_seal", box["id"]))["box"]["sealed"]
bad(call("box_save", {"title": "Changed", "what": "Changed text", "lid": "checkin"}, box["id"]), "sealed boxes are fixed")
assert ok(call("box_open", box["id"]))["box"]["opened"] == 1
ex = ok(call("box_example"))["box"]
lst = call("boxes_list")
assert len(lst["boxes"]) == 2 and lst["sealed"] == 1 and lst["packed"] == 1 and len(lst["lids"]) == 4
as_user(bob)
assert call("boxes_list")["boxes"] == [], "nobody sees another member's boxes"
bad(call("box_seal", box["id"])); bad(call("box_open", box["id"])); bad(call("box_let_go", box["id"]))
as_user(ana)
ok(call("box_let_go", ex["id"]))
assert len(call("boxes_list")["boxes"]) == 1

# ---------------------------------------------------------------------------------- grow plan, lessons, check-ups, home
as_user(None)
for fn, args in [("plan_list", ()), ("plan_add", ("x",)), ("lesson_done", ("bids", 3)), ("checkup_save", ("checkup", {"talk": 50})),
                 ("home_summary", ()), ("set_partner_name", ("Sam",)), ("progress_merge", ({},))]:
    assert denied(fn, *args), fn
as_user(ana)
assert ok(call("set_partner_name", "  Sam  "))["partner_name"] == "Sam"
assert call("get_me")["partner_name"] == "Sam"
bad(call("plan_add", "Not An Id!"))
item = ok(call("plan_add", "six-second-kiss"))["item"]
bad(call("plan_add", "six-second-kiss"), "no duplicates")
t = ok(call("plan_tick", item["id"], True))["item"]
assert t["this_week"] and t["streak"] == 1 and t["weeks"][-1]["on"] and len(t["weeks"]) == 8
assert not ok(call("plan_tick", item["id"], False))["item"]["this_week"]
as_user(bob)
bad(call("plan_tick", item["id"], True)); bad(call("plan_remove", item["id"]))
as_user(ana)
bad(call("lesson_done", "bids", 9)); bad(call("lesson_done", "bids", "3")); bad(call("lesson_done", "bids", True))
ok(call("lesson_done", "bids", 2))
ok(call("lesson_done", "bids", 1))
assert call("progress_get")["lessons"]["bids"]["score"] == 2, "the best score is kept"
merged = ok(call("progress_merge", {"bids": 3, "repair": 1, "BAD id": 2, "x": 99}))["lessons"]
assert merged["bids"]["score"] == 3 and "repair" in merged and len(merged) == 2
bad(call("checkup_save", "safety", {"fear": 100}), "the safety check is never saved")
bad(call("checkup_save", "checkup", {"talk": "high"}))
bad(call("checkup_save", "checkup", {}))
ck = ok(call("checkup_save", "checkup", {"talk": 62.4, "fights": 140}, "mid"))["item"]
assert ck["scores"] == {"talk": 62, "fights": 100}
assert len(call("checkups_for", "checkup")["items"]) == 1
as_user(bob)
bad(call("checkup_delete", ck["id"]))
assert call("checkups_for", "checkup")["items"] == []
as_user(ana)
home = call("home_summary")
assert home["partner_name"] == "Sam" and home["boxes"]["sealed"] == 1 and len(home["plan"]) == 1
assert "checkup" in home["checkups"] and home["lessons"]["bids"]["score"] == 3
ok(call("checkup_delete", ck["id"]))
ok(call("plan_remove", item["id"]))

# ---------------------------------------------------------------------------------- delete my account
carl = person("carl@example.com", "Carl")
as_user(carl)
ok(call("box_example")); ok(call("plan_add", "time-out")); ok(call("lesson_done", "bids", 3))
ok(call("baloney_send", "tip", "1", "Tip", "wrong"))
bad(call("delete_my_account", "yes"), "must type DELETE")
ok(call("delete_my_account", "delete"))
assert T.users.get(email="carl@example.com") is None and not T.boxes.search(title=M["BoxRoom"].EXAMPLE["title"])
assert T.baloney.get(kind="tip")["user"] is None, "baloney stays, without the name"
as_user(admin)
bad(call("delete_my_account", "DELETE"), "the only admin can't delete themself")
as_user(ana)

# ---------------------------------------------------------------------------------- two linked accounts (Couple, Apart, Evening)
dee, eli, fay = person("dee@example.com", "Dee"), person("eli.secret@example.com"), person("fay@example.com", "Fay")
COUPLE_CALLS = [("couple_state", ()), ("couple_code", ()), ("couple_look", ("x",)), ("couple_accept", ("x",)), ("couple_confirm", (True,)),
                ("couple_cancel", ()), ("couple_unlink", ()), ("notes_mine", ()), ("note_add", ("good", "x")), ("note_share", ("x", True)),
                ("note_delete", ("x",)), ("couple_view", ()), ("good_list", ()), ("apart_list", ()), ("apart_start", ("What now?",)),
                ("apart_answer", ("x", "y")), ("apart_withdraw", ("x",)), ("apart_skip", ("x",)), ("apart_old_delete", ("x",)),
                ("evening_get", ()), ("evening_save", ([], "20:30")), ("evening_had", ("2026-12-26",)), ("evenings_long", ())]
as_user(None)
for fn, args in COUPLE_CALLS:
    assert denied(fn, *args), "a guest can't call " + fn


def link_up(x, y):
    time.sleep(.03)  # Windows' clock moves in steps: keep "before" and "after" the link apart
    as_user(x)
    code = ok(call("couple_code"))["code"]
    as_user(y)
    ok(call("couple_accept", code))
    as_user(x)
    assert ok(call("couple_confirm", True))["state"]["linked"]
    time.sleep(.03)


as_user(dee)
old = ok(call("note_add", "good", "Written before anyone linked"))["item"]
assert not old["shared"] and not old["can_share"]
bad(call("note_add", "good", "Share with nobody", True, True), "sharing needs a link")
ok(call("evening_save", ["TH", "MO"], "20:30"))
code = ok(call("couple_code"))["code"]
assert not T.couple_links.search(code_hash=code), "the code itself is not stored"
bad(call("couple_accept", code), "not your own code")
as_user(eli)
bad(call("couple_look", "AAAAA-BBBBB"))
bad(call("couple_look", "dee@example.com"), "an email address is not a way in")
assert call("couple_look", code.lower().replace("-", " "))["who"] == "Dee"
assert T.couple_links.search(a=dee)[0]["status"] == "code", "looking changes nothing"
ok(call("couple_accept", code))
assert call("couple_state")["pending"] == "asked" and not call("couple_state")["linked"], "one yes is not a link"
as_user(fay)
bad(call("couple_accept", code), "a code works once")
as_user(dee)
st = call("couple_state")
assert st["pending"] == "answer" and st["who"] == "Your partner" and "eli" not in json.dumps(st).lower(), "no name made from an email"
time.sleep(.03)
ok(call("couple_confirm", True))
time.sleep(.03)
as_user(eli)
st = call("couple_state")
assert st["linked"] and st["partner"] == "Dee"
bad(call("couple_code"), "one link at a time")
v = call("couple_view")
assert v["from_partner"] == [] and v["from_me"] == [] and v["days"] == [], "nothing from before is shared"
as_user(dee)
bad(call("note_share", old["id"], True, True), "written before linking: never shared")
bad(call("note_add", "note", "A private thought", True), "sharing needs a confirmation")
priv = ok(call("note_add", "note", "My very private thought"))["item"]
pub = ok(call("note_add", "good", "You made soup", True, True))["item"]
assert pub["shared"] and not priv["shared"]
assert [x["text"] for x in call("couple_view")["from_me"]] == ["You made soup"], "the page lists exactly what is shared"
as_user(eli)
assert [x["text"] for x in call("couple_view")["from_partner"]] == ["You made soup"]
gl = call("good_list")
assert [x["text"] for x in gl["items"]] == ["You made soup"] and not gl["items"][0]["mine"]
everything = json.dumps([call("couple_view"), gl, call("notes_mine"), call("home_summary"), call("apart_list"), call("evening_get")])
for secret in ("private thought", "Written before", "dee@", "last_seen", '"TH"', '"MO"'):
    assert secret not in everything, "the partner got: " + secret
bad(call("note_delete", pub["id"]), "only your own lines")
bad(call("note_share", pub["id"], False))
for who in (fay, None):
    as_user(who)
    if who is None:
        assert denied("couple_view") and denied("good_list")
    else:
        assert call("couple_view")["from_partner"] == [] and call("good_list")["items"] == []
        bad(call("note_delete", pub["id"])); bad(call("note_share", priv["id"], True, True))
# evenings: only the days both picked are known
as_user(eli)
bad(call("evening_save", ["XX"], "20:30")); bad(call("evening_save", ["MO"], "25:00"))
ev = ok(call("evening_save", ["MO", "FR"], "21:00"))
assert ev["both"] == ["MO"] and "TH" not in json.dumps(ev)
assert ok(call("evening_had", "2026-12-26"))["had"] == ["2026-12-26"]
bad(call("evening_had", "yesterday"))
as_user(dee)
ev = call("evening_get")
assert ev["both"] == ["MO"] and ev["days"] == ["MO", "TH"] and ev["had"] == [] and "FR" not in json.dumps(ev)
# answer apart: nothing leaks before both are in
bad(call("apart_start", "Why?"))
rnd = ok(call("apart_start", "What do you miss from our first year?", "love-maps:3"))["round"]
rid = rnd["id"]
empty = json.dumps(call("apart_list"), sort_keys=True)
as_user(eli)
bad(call("apart_answer", rid, "Dancing in the kitchen"), "needs a confirmation")
r1 = ok(call("apart_answer", rid, "Dancing in the kitchen", True))["round"]
assert r1["state"] == "waiting" and "theirs" not in r1
as_user(dee)
assert json.dumps(call("apart_list"), sort_keys=True) == empty, "the same reply, byte for byte, whether the other answered or not"
assert [x["text"] for x in call("couple_view")["from_partner"]] == [], "and nothing on the shared page"
assert "kitchen" not in json.dumps([call("home_summary"), call("couple_view")])
as_user(eli)
assert not ok(call("apart_withdraw", rid))["opened"], "an answer can be taken away before opening"
bad(call("apart_withdraw", rid))
ok(call("apart_answer", rid, "Dancing in the kitchen, barefoot", True))
as_user(fay)
bad(call("apart_answer", rid, "I'm a stranger", True)); bad(call("apart_skip", rid)); bad(call("apart_withdraw", rid))
assert call("apart_list")["rounds"] == []
as_user(dee)
r2 = ok(call("apart_answer", rid, "Your terrible car", True))["round"]
assert r2["state"] == "open" and r2["theirs"] == "Dancing in the kitchen, barefoot"
bad(call("apart_answer", rid, "Changed my mind", True), "open answers are fixed")
bad(call("apart_skip", rid))
as_user(eli)
assert call("apart_list")["rounds"][0]["theirs"] == "Your terrible car"
assert ok(call("apart_withdraw", rid))["opened"], "an open answer can be taken back too"
as_user(dee)
assert call("apart_list")["rounds"][0]["theirs"] is None and "kitchen" not in json.dumps(call("couple_view"))
skip = ok(call("apart_start", "Shall we move to the coast?"))["round"]["id"]
ok(call("apart_answer", skip, "Never, sorry", True))
as_user(eli)
assert ok(call("apart_skip", skip))["round"]["state"] == "skipped"
assert "Never, sorry" not in json.dumps(call("apart_list")), "a question put away stays closed"
bad(call("apart_answer", skip, "Too late", True))
for i in range(3):
    ok(call("apart_start", "One more question, number %d?" % i))
bad(call("apart_start", "One question too many?"), "three at most")
# one pays, both have it; the paid texts never leave without it
PACK = {"cards": M["Extras"].SAMPLE + [{"set": "Then and now", "q": "PAIDTEXT question number %d, long enough?" % i} for i in range(36)],
        "evenings": [{"name": "Evening %d" % i, "start": "PAIDTEXT start", "questions": ["One?", "Two?", "Three?"], "end": "End"} for i in range(8)]}
assert denied("admin_pack_import", PACK) and denied("admin_pack")
as_user(admin)
bad(call("admin_pack_import", {"cards": []})); bad(call("admin_pack_import", dict(PACK, evenings=PACK["evenings"][:3])))
assert ok(call("admin_pack_import", PACK))["ready"]
for who in (None, dee, eli, fay):  # no Stripe key: nothing on sale, nothing given away
    as_user(who)
    bad(call("deck_cards"))
    s = call("extras_status")
    assert not s["on_sale"] and not s["deck"] and "PAIDTEXT" not in json.dumps(s) and len(s["sample"]) == 4
as_user(dee)
bad(call("evenings_long"))
anvil.secrets.SECRETS["stripe_secret_key"] = "sk_test_x"
assert call("extras_status")["on_sale"] and not call("extras_status")["deck"]
bad(call("deck_cards")); bad(call("evenings_long"))
T.lifetime_purchases.add_row(user=dee, email="dee@example.com", status="paid", amount=1900, created=now, updated=now)
for who in (dee, eli):
    as_user(who)
    assert len(ok(call("deck_cards"))["cards"]) == 40 and len(ok(call("evenings_long"))["evenings"]) == 8
as_user(fay)
bad(call("deck_cards")); bad(call("evenings_long"))
SID = "cs_test_guestbuyer1234567890"
as_user(None)
bad(call("deck_by_link", "nonsense"))
row = T.item_purchases.add_row(user=None, email="g@example.com", product="deck", status="paid", session=SID, created=now, updated=now)
for i in range(2):
    assert len(ok(call("deck_by_link", SID))["cards"]) == 40, "the guest's link works again and again"
bad(call("deck_cards"), "but only through the link")
row["status"] = "refunded"
bad(call("deck_by_link", SID), "a refund stops it")
# ending the link: at once, by either, and everything goes home
as_user(eli)
mine_e = ok(call("note_add", "good", "Eli's own shared line", True, True))["item"]
ok(call("couple_unlink"))
bad(call("couple_unlink"))
assert call("couple_view")["from_partner"] == [] and [x["text"] for x in call("good_list")["items"]] == ["Eli's own shared line"]
al = call("apart_list")
assert al["rounds"] == [] and [x["text"] for x in al["old"]] == ["Dancing in the kitchen, barefoot"] and "terrible car" not in json.dumps(al)
bad(call("deck_cards"), "the unlock stays with the one who paid")
as_user(dee)
v = call("couple_view")
assert not v["state"]["linked"] and v["from_partner"] == [] and v["from_me"] == []
assert "Eli's own" not in json.dumps(call("good_list")) and {x["text"] for x in call("apart_list")["old"]} == {"Your terrible car", "Never, sorry"}
assert len(ok(call("deck_cards"))["cards"]) == 40
bad(call("apart_answer", rid, "After the end", True))
link_up(dee, eli)  # the same two again: still nothing from before comes back
as_user(eli)
assert call("couple_view")["from_partner"] == [] and call("apart_list")["rounds"] == []
bad(call("note_share", mine_e["id"], True, True), "from before this link")
as_user(dee)
ok(call("note_add", "thanks", "Thank you for driving", True, True))
again = ok(call("apart_start", "What did you like about today?"))["round"]["id"]
ok(call("apart_answer", again, "The walk", True))
ok(call("delete_my_account", "DELETE"))
assert not T.couple_notes.search(author=dee) and not T.apart_answers.search(author=dee) and not T.evening_plans.search(owner=dee)
as_user(eli)
assert not call("couple_state")["linked"] and "driving" not in json.dumps([call("couple_view"), call("good_list"), call("apart_list")])
assert [x["text"] for x in call("apart_list")["old"]] == ["Dancing in the kitchen, barefoot"], "the other keeps their own words"
as_user(fay)
fc = ok(call("couple_code"))["code"]
T.couple_links.search(a=fay)[0]["expires"] = now - dt.timedelta(minutes=1)
as_user(eli)
bad(call("couple_accept", fc), "an old code is dead")
as_user(fay)
fc = ok(call("couple_code"))["code"]
as_user(eli)
ok(call("couple_accept", fc))
as_user(fay)
assert not ok(call("couple_confirm", False))["state"]["linked"]
as_user(eli)
assert call("couple_state")["pending"] is None
del anvil.secrets.SECRETS["stripe_secret_key"]

# ---------------------------------------------------------------------------------- reviews by a professional: hidden until complete
as_user(None)
assert call("reviews_public") == {}
as_user(ana)
assert denied("admin_review_save", "tool/time-out", {}, True) and denied("admin_reviews")
as_user(admin)
full = {"name": "A. Tester", "title": "Psychologist", "licence": "TEST 1", "reviewed_on": "2026-12-01", "what": "All steps"}
bad(call("admin_review_save", "tool/time-out", dict(full, licence=""), True), "every field is needed")
bad(call("admin_review_save", "tool/time-out", dict(full, reviewed_on="2999-01-01"), True), "not in the future")
ok(call("admin_review_save", "tool/time-out", full, False))
assert call("reviews_public") == {}, "filled in but not switched on"
ok(call("admin_review_save", "tool/time-out", full, True))
as_user(None)
assert list(call("reviews_public")) == ["tool/time-out"]
as_user(admin)
ok(call("admin_review_delete", "tool/time-out"))
as_user(ana)


# ---------------------------------------------------------------------------------- demo data
assert M["DemoData"].state() == "loaded", "Home loads the demo on first visit"
assert len(T.baloney.search(is_demo=True)) == len(M["DemoData"].DEMO_BALONEY)
assert call("boxes_list")["sealed"] == 1, "demo boxes belong to demo people, never to a member"
as_user(None)
assert ok(call("baloney_count", "tool", "time-out"))["count"] == 0, "demo baloney never counts in public numbers"
as_user(admin)
assert call("admin_overview")["boxes"] == 1, "the overview counts real boxes only"
ok(call("demo_remove"))
assert M["DemoData"].state() == "removed" and not T.users.search(is_demo=True) and not T.boxes.search(is_demo=True)
assert len(T.boxes.search()) == 1, "removing demo data keeps real data"
as_user(ana)
call("home_summary")
assert M["DemoData"].state() == "removed", "removed demo data doesn't come back by itself"
as_user(admin)
ok(call("demo_load"))
ok(call("demo_load"))
assert len(T.baloney.search(is_demo=True)) == len(M["DemoData"].DEMO_BALONEY), "reloading replaces the demo instead of doubling it"

# ---------------------------------------------------------------------------------- Privacy & Terms
if "legal_server" in M:
    as_user(ana)
    st = call("legal_state")
    assert st["signedIn"] and st["accepted_version"] is None
    ok(call("legal_accept", st["version"], "signup"))
    assert ana["legal_source"] == "signup" and call("legal_state")["accepted_version"] == st["version"]

# ---------------------------------------------------------------------------------- schema check (App Board): names only, never data
r = anvil.server.ENDPOINTS["/schema-check"](tables="users, boxes,no_such_table")
json.dumps(r)
assert "email" in r["tables"]["users"] and "title" in r["tables"]["boxes"] and r["tables"]["no_such_table"] is None, r

# ---------------------------------------------------------------------------------- every callable is covered by a permission check
# A callable that changes data without require_user / a C.require_* check is a security hole. List the public ones here.
PUBLIC = {"log_client_error", "get_me", "session_ping", "submit_feedback", "baloney_count", "baloney_send", "legal_state", "legal_accept", "lifetime_status", "lifetime_confirm", "reviews_public", "extras_status", "deck_cards", "deck_by_link", "items_status", "items_checkout", "items_confirm", "recordings_page", "recordings_all", "recording_link", "principle_for", "principles_all"}
for name, (f, need) in sorted(anvil.server.CALLABLES.items()):
    if name in PUBLIC:
        continue
    assert need, "%s is callable by anyone: add require_user=True (or list it in PUBLIC in test_server.py)" % name

print("ALL OK (%d server functions)" % len(anvil.server.CALLABLES))
