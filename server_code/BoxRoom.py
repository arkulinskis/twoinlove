"""The Box Room (#boxes): a member packs something from the past into a box (what happened, what to keep from it,
a lid rule), seals it, and may open it again only on purpose. Private: only the owner ever sees a box.

A box is "packed" until sealed_at is set. Opening a sealed box doesn't unseal it: it counts the openings, so the
member can see how often an old thing gets pulled out. Letting go deletes it for good.
"""
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C

LIDS = {
    "together": "We open it only together, by appointment",
    "checkin": "It may come up at our weekly check-in, nowhere else",
    "counsellor": "Only with a counsellor in the room",
    "forever": "Sealed for good: we don't reopen it",
}
COLORS = ("rose", "plum", "lilac", "blush")
MAX_BOXES = 60

EXAMPLE = {
    "title": "The missed birthday dinner",
    "what": "Three years ago you worked late on my birthday and forgot to call. I ate alone at the restaurant "
            "and we fought about it for a week. It still comes up whenever you're late.",
    "keep": "I learned I need to say out loud when a day matters to me, and you learned to put dates in your "
            "phone. We both want birthdays to be ours again.",
    "lid": "checkin",
    "color": "rose",
}


def box_dict(r):
    sealed = r["sealed_at"] is not None
    return {"id": r.get_id(), "title": r["title"] or "", "what": r["what"] or "", "keep": r["keep"] or "",
            "lid": r["lid"] or "together", "lid_label": LIDS.get(r["lid"] or "together", ""),
            "color": r["color"] if r["color"] in COLORS else "rose", "created": C.iso(r["created"]),
            "sealed": sealed, "sealed_at": C.iso(r["sealed_at"]), "opened": int(r["opened"] or 0),
            "last_opened": C.iso(r["last_opened"])}


def _mine(box_id):
    me = C.require_user()
    r = C.row_by_id(app_tables.boxes, box_id)
    if r is None or r["owner"] != me:
        return None
    return r


def _clean(data):
    data = data if isinstance(data, dict) else {}
    title = C.text(data.get("title"), 80)
    what = C.text(data.get("what"), 3000, multiline=True)
    keep = C.text(data.get("keep"), 1500, multiline=True)
    lid = data.get("lid") if data.get("lid") in LIDS else None
    color = data.get("color") if data.get("color") in COLORS else "rose"
    if len(title) < 2:
        return None, C.fail("Give the box a short label (at least 2 characters).")
    if len(what) < 5:
        return None, C.fail("Write a few words about what goes in the box.")
    if lid is None:
        return None, C.fail("Choose a lid rule.")
    return {"title": title, "what": what, "keep": keep, "lid": lid, "color": color}, None


@anvil.server.callable(require_user=True)
def boxes_list():
    me = C.require_user()
    rows = app_tables.boxes.search(tables.order_by("created", ascending=False), owner=me)
    boxes = [box_dict(r) for r in rows]
    return {"boxes": boxes, "lids": [{"id": k, "label": v} for k, v in LIDS.items()],
            "sealed": len([b for b in boxes if b["sealed"]]), "packed": len([b for b in boxes if not b["sealed"]])}


@anvil.server.callable(require_user=True)
def box_save(data, box_id=None):
    """Pack a new box, or change a box that isn't sealed yet."""
    me = C.require_user()
    clean, err = _clean(data)
    if err:
        return err
    if box_id:
        r = _mine(box_id)
        if r is None:
            return C.fail("That box isn't yours or no longer exists.")
        if r["sealed_at"] is not None:
            return C.fail("A sealed box can't be changed. Open it on purpose, or let it go.")
        r.update(**clean)
    else:
        if len(app_tables.boxes.search(owner=me)) >= MAX_BOXES:
            return C.fail("That's %d boxes. Let some go before packing more." % MAX_BOXES)
        r = app_tables.boxes.add_row(owner=me, created=C.now(), opened=0, is_demo=False, **clean)
    return C.ok(box=box_dict(r))


@anvil.server.callable(require_user=True)
def box_example():
    """Pack the example box, so a new member can see how one looks (they can edit it or let it go)."""
    me = C.require_user()
    if len(app_tables.boxes.search(owner=me)) >= MAX_BOXES:
        return C.fail("You already have plenty of boxes.")
    e = EXAMPLE
    r = app_tables.boxes.add_row(owner=me, created=C.now(), opened=0, is_demo=False, title=e["title"], what=e["what"],
                                 keep=e["keep"], lid=e["lid"], color=e["color"])
    return C.ok(box=box_dict(r))


@anvil.server.callable(require_user=True)
def box_seal(box_id):
    r = _mine(box_id)
    if r is None:
        return C.fail("That box isn't yours or no longer exists.")
    if r["sealed_at"] is None:
        r["sealed_at"] = C.now()
    return C.ok(box=box_dict(r))


@anvil.server.callable(require_user=True)
def box_open(box_id):
    """Open a sealed box on purpose: counted, still sealed."""
    r = _mine(box_id)
    if r is None:
        return C.fail("That box isn't yours or no longer exists.")
    if r["sealed_at"] is None:
        return C.fail("This box isn't sealed yet.")
    r.update(opened=int(r["opened"] or 0) + 1, last_opened=C.now())
    return C.ok(box=box_dict(r))


@anvil.server.callable(require_user=True)
def box_let_go(box_id):
    r = _mine(box_id)
    if r is None:
        return C.fail("That box isn't yours or no longer exists.")
    r.delete()
    return C.ok()
