"""Small things the pages for two share: asking before anything is shared, saving a line, calendar files, the extras.

    twos.ask_share(text, who)      the confirmation shown before EVERY share; True only after "Yes, share it"
    twos.add(kind, text, share, who)   saves a note ("note", "good", "thanks"), asking first when it is shared
    twos.extras(refresh=False)     extras_status(): what is sold, what this person has
    twos.need_account(target)      guests: remember the page and go to sign-up; True when they were sent there
    twos.link_line()               one line about the link, for page heads
"""
import json

import anvil.server
from anvil import confirm
from anvil.js import window

from . import router, state

_c: dict = {}


def ask_share(text, who, later=False):
    short = text if len(text) < 160 else text[:157].rstrip() + "..."
    when = "once both answers are in" if later else "from now on"
    return bool(confirm("%s can read this %s:\n\n\"%s\"\n\nYou can take it back at any time, but they may have read it by then." % (who, when, short),
                        title="Share this with %s?" % who, buttons=[("Keep it private", False), ("Yes, share it", True)], role="app-dialog"))


def add(kind, text, share=False, who="your partner"):
    text = (text or "").strip()
    if share and len(text) >= 2 and not ask_share(text, who):
        return None
    r = state.call("note_add", kind, text, bool(share), bool(share))
    if r:
        state.toast("Shared with %s." % who if share else "Saved. Only you can see it.", "ok")
        return r["item"]
    return None


def extras(refresh=False):
    me = (state.me() or {}).get("id")
    if refresh or "x" not in _c or _c.get("me") != me:
        _c["x"], _c["me"] = anvil.server.call("extras_status"), me
    return _c["x"]


def need_account(target):
    if state.me():
        return False
    router.remember_after(target)
    router.go("auth", "signup")
    return True


def ics(**values):
    window.TW.ics(json.dumps(values))


def copy(text):
    state.toast("Copied." if window.TW.copy(text) else "Your browser didn't allow copying. Select the text instead.", "ok")


def nodes(root, selector):
    """The matching elements inside a DOM node, as a plain list."""
    found = root.querySelectorAll(selector)
    return [found.item(i) for i in range(int(found.length))]
