from anvil import *
import json

from anvil.js import window

from ._anvil_designer import DraftTemplate
from ... import state, twos, yb

EXAMPLE = "You never listen to me. Last night I felt so lonely at dinner. I'm sorry I shouted, but you were on your phone again. I want us to talk like we used to."
EXAMPLE_MOMENT = "you were on your phone at dinner last night"


class Draft(DraftTemplate):
    """#draft: a hurt sentence, looked at with fixed rules (TW.draft in tw-kit.js), then rebuilt from the person's own
    words. Fear, force or threats stop it and point to Safety. Nothing is sent; members can save the result privately."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.fields = [self.moment, self.feel, self.part, self.ask]
        for f in self.fields:
            f.add_event_handler("change", self._build)
        self.danger_part.visible = self.work_part.visible = self.final_part.visible = False

    def example_click(self, event):
        self.raw.text = EXAMPLE
        self._look()
        self.moment.text = EXAMPLE_MOMENT
        self._build()

    @handle("look_button", "click")
    def look_button_click(self, **event_args):
        self._look()

    def _look(self):
        if len((self.raw.text or "").strip()) < 4:
            state.toast("Write a sentence first, any sentence.", "error")
            return
        d = json.loads(str(window.TW.draft.look(self.raw.text)))
        self._danger(d["danger"])
        if d["danger"]:
            return
        self.notes_panel.items = d["notes"]
        n = len(d["notes"])
        self.notes_head.visible = bool(n)
        self.calm_line.text = "" if n else "No phrase stands out as an attack. If it still feels sharp, the four lines beside this may help you find why."
        self.calm_line.visible = not n
        for box, key in ((self.feel, "feel"), (self.part, "part"), (self.ask, "ask")):
            if d[key] and not (box.text or "").strip():
                box.text = d[key]
        self.moment.text = self.moment.text or ""
        self._build()
        self.work_part.scroll_into_view()

    def _danger(self, on):
        self.danger_part.visible = on
        self.work_part.visible = not on
        if on:
            self.final_part.visible = False

    def _build(self, **event_args):
        vals = {k: (f.text or "") for k, f in zip(("moment", "feel", "part", "ask"), self.fields)}
        if window.TW.draft.danger(" . ".join(vals.values())):
            self._danger(True)
            return
        self._danger(False)
        text = str(window.TW.draft.build(json.dumps(dict(vals, name=yb.partner()))))
        self.final_part.visible = bool(text)
        self.dom_nodes["final"].textContent = text
        again = json.loads(str(window.TW.draft.look(text)))["notes"] if text else []
        self.final_note.text = ("Still in there: \"%s\". %s" % (again[0]["quote"], again[0]["instead"])) if again else ""
        self.final_note.visible = bool(again)
        self.save_button.visible = bool(state.me())

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        twos.copy(str(self.dom_nodes["final"].textContent))

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        if twos.add("note", str(self.dom_nodes["final"].textContent)):
            self.save_button.visible = False
