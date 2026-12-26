"""The app starts here (anvil.yaml: startup module). One server call to learn who is signed in (Anvil's loading
spinner shows meanwhile), the Privacy & Terms kit, then the page for the address in the browser bar."""
import anvil.server
from anvil.js import window

from . import legal, router, session_guard, state

session_guard.start()  # an expired server session reloads quietly instead of "Session expired, refresh now"
LEGAL_THEME = {"accent": "#b0146b"}  # colours for the Privacy & Terms page (match --c-brand in app.css)

legal.setup(LEGAL_THEME)
state.set_me(anvil.server.call("get_me"))
if state.me():
    legal.refresh_soon()
from . import lifetime  # one-time unlock: free until the App Secret stripe_secret_key is set
lifetime.handle_return()
from . import items  # the printable deck on its own (ItemShop.py), also without an account
_back = str(window.location.hash or "")
items.handle_return()
if _back.startswith("#item/cs_") and str(window.location.hash or "").startswith("#deck"):
    window.history.replaceState(None, "", "#deck/my/" + _back[6:].split("?")[0])  # the buyer's own link to the cards
router.start()
