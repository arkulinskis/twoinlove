"""What THIS app sells one at a time (ItemShop.py is the same in every app; this file is the app's own).

PRODUCTS = {code: {...}}:
    name         shown on the offer and on Stripe       price     USD, once
    description  one short line for the offer            per_ref   True: bought for one thing (a book, a job)
    days         lasts this many days (boosts)           kind      "unlock" (default) or "support" (unlocks nothing)
    capture      "manual" (held for review) / "automatic"; default manual from $10, automatic below
    guest        True: no account needed (supporter buttons in apps without sign-in)
Written by tools/payments_rollout.py; edit freely afterwards.
"""
APP_NAME = "Twoinlove"
PRODUCTS = {
    # The text of the cards is in the table paid_packs (Extras.py), never in this repo.
    "deck": {"name": "40 printable talk cards", "price": 9, "guest": True, "capture": "automatic",
             "description": "40 new questions to print, cut and fold, on A4 or Letter. No account needed."},
}
