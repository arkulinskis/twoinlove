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
    "safety": (None, "Safety and help"),
    "profile": ("user", "Your profile"),
    "admin": ("admin", "Admin"),
}
# main menu: header + phone tab bar. Members and visitors get different ones (at most 4 each).
NAV = [("home", "Home", "home"), ("knots", "Untangle", "knot"), ("learn", "Learn", "book"), ("boxes", "Boxes", "box")]
NAV_GUEST = [("knots", "Untangle", "knot"), ("checks", "Check-up", "pulse"), ("learn", "Learn", "book"),
             ("tools", "Grow", "sprout")]
# pages that light up a menu entry when open
NAV_PARENT = {"knot": "knots", "lesson": "learn", "check": "checks", "tool": "tools", "plan": "home", "cards": "learn"}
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


def show():
    """Open the page for the current address."""
    name, args = parse(window.location.hash)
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
    title = PAGES[name][1]
    window.document.title = title + " · " + APP_NAME
    window.UI_READY = False
    page = _form(name)(args=args)
    if getattr(page, "page_title", None):
        window.document.title = str(getattr(page, "page_title")) + " · " + APP_NAME
    anvil.open_form(page)
    shell = getattr(page, "layout", None)
    if shell is not None and hasattr(shell, "refresh"):
        shell.refresh(name)  # Anvil reuses the layout between pages: tell it who is signed in and which page is open
    window.scrollTo(0, 0)
    window.UI_READY = True  # tests and screenshots wait for this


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
    h = a.getAttribute("href")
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
