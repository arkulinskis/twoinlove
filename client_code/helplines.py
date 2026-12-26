"""Help lines shown on Safety and in the safety check. Each one was read on its own official page on CHECKED.

Before changing a number: open the official page (`page`), copy it from there, and change CHECKED only when every line
was checked again. item = {where, name, how, href, note, page}."""
CHECKED = "26 December 2026"

LINES = [
    {"where": "United States", "name": "National Domestic Violence Hotline", "how": "1-800-799-7233", "href": "tel:18007997233",
     "note": "Text START to 88788, or chat on the website. Video phone for Deaf callers: 855-812-1001.", "page": "https://www.thehotline.org"},
    {"where": "Canada", "name": "ShelterSafe: shelters and lines near you", "how": "sheltersafe.ca", "href": "https://sheltersafe.ca",
     "note": "A map of every province and territory. They advise calling from a phone your partner can't get to.", "page": "https://sheltersafe.ca"},
    {"where": "Québec", "name": "SOS violence conjugale", "how": "1 800 363-9010", "href": "tel:18003639010",
     "note": "Day and night, free. Text 1 438 601-1211, or chat on the website.", "page": "https://sosviolenceconjugale.ca"},
    {"where": "United Kingdom", "name": "National Domestic Abuse Helpline (Refuge)", "how": "0808 2000 247", "href": "tel:08082000247",
     "note": "Day and night, free. Sign language service on weekdays, 10am to 6pm.", "page": "https://www.nationaldahelpline.org.uk"},
    {"where": "United Kingdom", "name": "Men's Advice Line (Respect)", "how": "0808 801 0327", "href": "tel:08088010327",
     "note": "For men who are being hurt or controlled. Monday to Friday, 10am to 5pm.", "page": "https://mensadviceline.org.uk"},
    {"where": "United Kingdom", "name": "Galop, for LGBT+ people", "how": "0800 999 5428", "href": "tel:08009995428",
     "note": "Weekdays. Hours can change, so look at the website first.", "page": "https://galop.org.uk"},
    {"where": "Australia", "name": "1800RESPECT", "how": "1800 737 732", "href": "tel:1800737732",
     "note": "Day and night. Text 0458 737 732, or chat on the website.", "page": "https://www.1800respect.org.au"},
    {"where": "France", "name": "Violences Femmes Info", "how": "3919", "href": "tel:3919",
     "note": "Day and night, free and anonymous. Not for emergencies: call 17 or 112, or text 114 if you are deaf or can't speak.", "page": "https://www.solidaritefemmes.org"},
    {"where": "Latvia", "name": "Help line for victims of crime", "how": "116006", "href": "tel:116006",
     "note": "Free, every day from 12:00 to 22:00.", "page": "https://cietusajiem.lv"},
    {"where": "Another country", "name": "Find a Helpline", "how": "findahelpline.com", "href": "https://findahelpline.com",
     "note": "Lists free lines in many countries. Choose yours, then domestic violence.", "page": "https://findahelpline.com"},
]
EMERGENCY = {"United States": "911", "Canada": "911 (in Nunavut, call the local police number)", "Québec": "911", "United Kingdom": "999",
             "Australia": "000", "France": "17 or 112", "Latvia": "112", "Another country": "your local emergency number"}


def countries():
    out = []
    for x in LINES:
        if x["where"] not in out:
            out.append(x["where"])
    return out


def for_country(where):
    return [x for x in LINES if x["where"] == where]
