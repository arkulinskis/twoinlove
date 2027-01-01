"""Page addresses: #name/arg1/arg2 -> a page Form (open_form), with sign-in rules.

Links in templates are plain <a href="#home">; code calls router.go("item", id).

    PAGES[name] = (who may open it, browser-tab title)   who: None = anyone, "guest" = signed out only, "user", "admin"
    NAV = the main menu (header + phone tab bar, signed-in people): (page, label, icon). At most 4.
New page: add it to PAGES, to _form() and (if it belongs in the menu) to NAV.
"""
import anvil
import anvil.js
from anvil.js import window

from . import state

PAGES = {
    "landing": (None, "No undo, but boxes"),
    "auth": ("guest", "Sign in"),
    "home": ("user", "Our place"),
    "knots": (None, "Untangle a knot"),
    "knot": (None, "Knot"),
    "tools": (None, "Ways to grow"),
    "tool": (None, "Tool"),
    "learn": (None, "Learn"),
    "lesson": (None, "Lesson"),
    "checks": (None, "Check-ups"),
    "check": (None, "Check-up"),
    "cards": (None, "Talk cards"),
    "boxes": (None, "The Box Room"),
    "plan": ("user", "Grow plan"),
    "safety": (None, ""),  # no page name in the tab or the history, on purpose
    "shared": ("user", "What your partner can see"),
    "link": ("user", "What your partner can see"),
    "apart": ("user", "Answer apart"),
    "good": ("user", "Our good list"),
    "evening": (None, "Ten minutes"),
    "pause": (None, "Pause"),
    "draft": (None, "Repair drafts"),
    "therapist": (None, "Finding a therapist"),
    "deck": (None, "Printable cards"),
    "principles": (None, "First principles"),
    "audio": (None, "Listen to the course"),
    "profile": ("user", "Your profile"),
    "admin": ("admin", "Admin"),
}
# main menu: header + phone tab bar. Members and visitors get different ones (at most 4 each).
NAV = [("home", "Home", "home"), ("knots", "Untangle", "knot"), ("learn", "Learn", "book"), ("boxes", "Boxes", "box")]
NAV_GUEST = [("knots", "Untangle", "knot"), ("checks", "Check-up", "pulse"), ("learn", "Learn", "book"),
             ("tools", "Grow", "sprout")]
# pages that light up a menu entry when open
NAV_PARENT = {"knot": "knots", "lesson": "learn", "check": "checks", "tool": "tools", "plan": "home", "cards": "learn",
              "pause": "tools", "draft": "tools", "evening": "tools", "good": "home", "apart": "home", "shared": "home", "link": "home",
              "deck": "tools", "therapist": "tools"}
APP_NAME = "Twoinlove"
_r: dict = {"after": "", "listening": False}


def _form(name):
    """The page's Form class (imported when first needed, so start-up stays quick)."""
    if name == "landing":
        from .Pages.Landing import Landing
        return Landing
    if name == "auth":
        from .Pages.Auth import Auth
        return Auth
    if name == "home":
        from .Pages.Home import Home
        return Home
    if name == "knots":
        from .Pages.Knots import Knots
        return Knots
    if name == "knot":
        from .Pages.Knot import Knot
        return Knot
    if name == "tools":
        from .Pages.Tools import Tools
        return Tools
    if name == "tool":
        from .Pages.Tool import Tool
        return Tool
    if name == "learn":
        from .Pages.Learn import Learn
        return Learn
    if name == "lesson":
        from .Pages.Lesson import Lesson
        return Lesson
    if name == "checks":
        from .Pages.Checks import Checks
        return Checks
    if name == "check":
        from .Pages.Check import Check
        return Check
    if name == "cards":
        from .Pages.Cards import Cards
        return Cards
    if name == "boxes":
        from .Pages.Boxes import Boxes
        return Boxes
    if name == "plan":
        from .Pages.Plan import Plan
        return Plan
    if name == "safety":
        from .Pages.Safety import Safety
        return Safety
    if name in ("shared", "link"):
        from .Pages.Shared import Shared
        return Shared
    if name == "apart":
        from .Pages.Apart import Apart
        return Apart
    if name == "good":
        from .Pages.Good import Good
        return Good
    if name == "evening":
        from .Pages.Evening import Evening
        return Evening
    if name == "pause":
        from .Pages.Pause import Pause
        return Pause
    if name == "draft":
        from .Pages.Draft import Draft
        return Draft
    if name == "therapist":
        from .Pages.Therapist import Therapist
        return Therapist
    if name == "deck":
        from .Pages.Deck import Deck
        return Deck
    if name == "principles":
        from .Pages.Principles import Principles
        return Principles
    if name == "audio":
        from .Pages.Audio import Audio
        return Audio
    if name == "profile":
        from .Pages.Profile import Profile
        return Profile
    from .Pages.Admin import Admin
    return Admin


def parse(hash_text):
    h = (hash_text or "").lstrip("#").lstrip("!").lstrip("/").split("?")[0]
    parts = [window.decodeURIComponent(p) for p in h.split("/") if p]
    return (parts[0] if parts else ""), parts[1:]


def href(name, *args):
    """'#name/arg1/arg2' with every part URL-encoded (row ids contain brackets and commas)."""
    return "#" + "/".join([name] + [window.encodeURIComponent(str(a)) for a in args if a not in (None, "")])


def home_page():
    return "home" if state.me() else "landing"


QUIET = {"#safety": "safety", "#check/safety": "safe-check"}  # links to these don't touch the address, title or history


def _tab(title):
    window.document.title = (title + " · " if title else "") + APP_NAME


def quiet(what):
    """Open Safety or the private safety check over the current address: no history entry, a neutral title, and for the
    check nothing at all is sent to the server. Leaving works like from any page (every link, or router.show())."""
    window.UI_READY = False
    if what == "safe-check":
        from .Pages.SafeCheck import SafeCheck
        page = SafeCheck()
    else:
        page = _form("safety")()
    _tab("")
    _open(page, "safety")


def _open(page, name):
    anvil.open_form(page)
    shell = getattr(page, "layout", None)
    if shell is not None and hasattr(shell, "refresh"):
        shell.refresh(name)  # Anvil reuses the layout between pages: tell it who is signed in and which page is open
    window.scrollTo(0, 0)
    window.UI_READY = True  # tests and screenshots wait for this


def show():
    """Open the page for the current address."""
    name, args = parse(window.location.hash)
    if name == "check" and args[:1] == ["safety"]:  # typed or bookmarked: take the name out of the address first
        replace("checks")
        quiet("safe-check")
        return
    if name not in PAGES:
        name, args = home_page(), []
    who = PAGES[name][0]
    if who == "guest" and state.me():
        name, args = "home", []
    elif who in ("user", "admin") and not state.me():
        _r["after"] = window.location.hash
        name, args = "auth", []
    elif who == "admin" and not state.is_admin():
        state.toast("That page is for admins only.", "error")
        name, args = "home", []
    _tab(PAGES[name][1])
    window.UI_READY = False
    page = _form(name)(args=args)
    if getattr(page, "page_title", None):
        _tab(str(getattr(page, "page_title")))
    _open(page, name)


def go(name, *args):
    """Go to a page. Same address again = reload the page."""
    target = href(name, *args)
    if window.location.hash == target:
        show()
    else:
        window.location.hash = target


def replace(name, *args):
    """Change the address without opening anything (a page that switches its own view)."""
    window.history.replaceState(None, "", href(name, *args))


def after_sign_in():
    """Where to go once someone signs in: the page they were heading for, or home."""
    target = _r["after"]
    _r["after"] = ""
    if target and target != window.location.hash:
        window.location.hash = target
    else:
        go("home")


def remember_after(target):
    _r["after"] = target


def _on_hash(event):
    show()


def _on_click(event):
    """In-app #links set the hash themselves: Anvil's <base href> would otherwise reload the whole app when the
    address carries a query string (Campfire's lesson)."""
    a = event.target.closest("a[href^='#']") if getattr(event.target, "closest", None) else None
    if a is None or event.defaultPrevented or event.button != 0 or event.metaKey or event.ctrlKey or event.shiftKey:
        return
    if a.getAttribute("target"):
        return
    event.preventDefault()
    h = str(a.getAttribute("href"))
    if h in QUIET:
        quiet(QUIET[h])
        return
    if window.location.hash == h:
        show()
    else:
        window.location.hash = h


def start():
    if not _r["listening"]:
        window.addEventListener("hashchange", anvil.js.report_exceptions(_on_hash))
        window.document.addEventListener("click", anvil.js.report_exceptions(_on_click))
        _r["listening"] = True
    show()
