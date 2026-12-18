"""One-off generator (kept for reference): writes Twoinlove's Items, Components and Dialogs forms.
    python -I tools/forms_parts.py
Edit the forms themselves afterwards; this file isn't the source of truth once they exist."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {}

# ------------------------------------------------------------------------------------------ Items/Card
FILES["Items/Card/form_template.html"] = r'''<div class="yb-card-host">
  <a class="yb-card" anvil:name="link">
    <span class="yb-card-ic" aria-hidden="true"><i class="ic" anvil:name="icon"></i></span>
    <span class="yb-card-tx">
      <anvil-component type="Label" name="name" prop:role='["card-name"]' bind:text="self.item['name']"></anvil-component>
      <anvil-component type="Label" name="line" prop:role='["card-line"]' bind:text="self.item.get('line', '')"></anvil-component>
      <anvil-component type="Label" name="meta" prop:role='["card-meta"]' bind:text="self.item.get('meta', '')"></anvil-component>
    </span>
  </a>
</div>
'''
FILES["Items/Card/__init__.py"] = r'''from anvil import *

from ._anvil_designer import CardTemplate
from ... import state


class Card(CardTemplate):
    """A link card used everywhere (knots, tools, lessons, check-ups, decks, search results).
    item = {href, name, line, meta, icon, tone}; tone "urgent" or "done" tints it."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        state.set_attr(self.link, "href", i.get("href") or "#")
        self.icon.classes.add("ic-" + (i.get("icon") or "heart"))
        self.meta.visible = bool(i.get("meta"))
        self.line.visible = bool(i.get("line"))
        if i.get("tone"):
            self.link.classes.add("tone-" + i["tone"])
'''

# ------------------------------------------------------------------------------------------ Items/Chip
FILES["Items/Chip/form_template.html"] = r'''<div class="yb-chip-host"><a class="yb-chip" anvil:name="link"><i class="ic" anvil:name="icon"></i><anvil-component type="Label" name="label" prop:role='["chip-text"]' bind:text="self.item['label']"></anvil-component></a></div>
'''
FILES["Items/Chip/__init__.py"] = r'''from anvil import *

from ._anvil_designer import ChipTemplate
from ... import state


class Chip(ChipTemplate):
    """A filter / related-link chip. item = {href, label, icon, on}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        state.set_attr(self.link, "href", i.get("href") or "#")
        self.icon.visible = bool(i.get("icon"))
        if i.get("icon"):
            self.icon.classes.add("ic-" + i["icon"])
        self.link.classes["on"] = bool(i.get("on"))
        if i.get("on"):
            state.set_attr(self.link, "aria-current", "page")
'''

# ------------------------------------------------------------------------------------------ Items/Li (heart bullets)
FILES["Items/Li/form_template.html"] = r'''<div class="yb-li" role="listitem"><span class="yb-hb" aria-hidden="true"></span><anvil-component type="Label" name="text" prop:role='["li-text"]' bind:text="self.item['text']"></anvil-component></div>
'''
FILES["Items/Li/__init__.py"] = r'''from anvil import *

from ._anvil_designer import LiTemplate


class Li(LiTemplate):
    """One line of a heart-bulleted list. item = {text}."""

    def __init__(self, **properties):
        super().__init__(**properties)
'''

# ------------------------------------------------------------------------------------------ Items/Step (numbered)
FILES["Items/Step/form_template.html"] = r'''<div class="yb-step" role="listitem"><span class="yb-step-n" aria-hidden="true"><anvil-component type="Label" name="n" bind:text="str(self.item['n'])"></anvil-component></span><anvil-component type="Label" name="text" prop:role='["li-text"]' bind:text="self.item['text']"></anvil-component></div>
'''
FILES["Items/Step/__init__.py"] = r'''from anvil import *

from ._anvil_designer import StepTemplate


class Step(StepTemplate):
    """One numbered step. item = {n, text}."""

    def __init__(self, **properties):
        super().__init__(**properties)
'''

# ------------------------------------------------------------------------------------------ Items/Para
FILES["Items/Para/form_template.html"] = r'''<div class="yb-para"><anvil-component type="Label" name="text" prop:role='["para"]' bind:text="self.item['text']"></anvil-component></div>
'''
FILES["Items/Para/__init__.py"] = r'''from anvil import *

from ._anvil_designer import ParaTemplate


class Para(ParaTemplate):
    """One paragraph of reading text. item = {text}."""

    def __init__(self, **properties):
        super().__init__(**properties)
'''

# ------------------------------------------------------------------------------------------ Items/QuizQ
FILES["Items/QuizQ/form_template.html"] = r'''<div class="yb-quiz-host">
  <div class="yb-quiz" anvil:name="box">
    <anvil-component type="Label" name="q" prop:role='["quiz-q"]' bind:text="self.item['q']"></anvil-component>
    <div class="yb-quiz-opts" role="group" anvil:name="opts">
      <anvil-component type="Button" name="o0" prop:role='["quiz-opt"]'></anvil-component>
      <anvil-component type="Button" name="o1" prop:role='["quiz-opt"]'></anvil-component>
      <anvil-component type="Button" name="o2" prop:role='["quiz-opt"]'></anvil-component>
      <anvil-component type="Button" name="o3" prop:role='["quiz-opt"]'></anvil-component>
    </div>
    <anvil-component type="Label" name="why" prop:role='["quiz-why"]'></anvil-component>
  </div>
</div>
'''
FILES["Items/QuizQ/__init__.py"] = r'''from anvil import *

from ._anvil_designer import QuizQTemplate
from ... import state


class QuizQ(QuizQTemplate):
    """One quiz question. item = {q, options, answer, why, n}. Choosing an option locks it, shows right / not quite
    and the explanation, and raises x-answered(right=...) on the panel."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.btns = [self.o0, self.o1, self.o2, self.o3]
        opts = self.item.get("options") or []
        for i, b in enumerate(self.btns):
            b.visible = i < len(opts)
            if i < len(opts):
                b.text = opts[i]
        self.why.visible = False
        state.set_attr(self.opts, "aria-label", "Question %s" % self.item.get("n", ""))
        self.chosen = None

    def _pick(self, k):
        if self.chosen is not None:
            return
        self.chosen = k
        right = k == self.item.get("answer")
        for i, b in enumerate(self.btns):
            roles = ["quiz-opt"]
            if i == self.item.get("answer"):
                roles.append("right")
            elif i == k:
                roles.append("wrong")
            b.role = roles
            b.enabled = False
        self.why.text = ("Right. " if right else "Not quite. ") + (self.item.get("why") or "")
        self.why.role = ["quiz-why", "ok" if right else "no"]
        self.why.visible = True
        state.live(self.why)
        self.parent.raise_event("x-answered", right=right)

    @handle("o0", "click")
    def o0_click(self, **event_args):
        self._pick(0)

    @handle("o1", "click")
    def o1_click(self, **event_args):
        self._pick(1)

    @handle("o2", "click")
    def o2_click(self, **event_args):
        self._pick(2)

    @handle("o3", "click")
    def o3_click(self, **event_args):
        self._pick(3)
'''

# ------------------------------------------------------------------------------------------ Items/CheckQ
FILES["Items/CheckQ/form_template.html"] = r'''<div class="yb-cq-host">
  <div class="yb-cq" anvil:name="box">
    <div class="yb-cq-top"><span class="yb-cq-n" aria-hidden="true"><anvil-component type="Label" name="n" bind:text="str(self.item['n'])"></anvil-component></span><anvil-component type="Label" name="q" prop:role='["cq-q"]' bind:text="self.item['q']"></anvil-component></div>
    <div class="yb-cq-scale" role="group" anvil:name="scale">
      <anvil-component type="Button" name="s0" prop:role='["cq-opt"]'></anvil-component>
      <anvil-component type="Button" name="s1" prop:role='["cq-opt"]'></anvil-component>
      <anvil-component type="Button" name="s2" prop:role='["cq-opt"]'></anvil-component>
      <anvil-component type="Button" name="s3" prop:role='["cq-opt"]'></anvil-component>
      <anvil-component type="Button" name="s4" prop:role='["cq-opt"]'></anvil-component>
    </div>
  </div>
</div>
'''
FILES["Items/CheckQ/__init__.py"] = r'''from anvil import *

from ._anvil_designer import CheckQTemplate
from ... import state


class CheckQ(CheckQTemplate):
    """One statement of a check-up. item = {n, q, scale, v (None or the chosen index)}. A choice is stored in
    item["v"] and raises x-answer on the panel."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.btns = [self.s0, self.s1, self.s2, self.s3, self.s4]
        scale = self.item.get("scale") or []
        self.box.classes["wide"] = len(scale) > 2
        for i, b in enumerate(self.btns):
            b.visible = i < len(scale)
            if i < len(scale):
                b.text = scale[i]
        state.set_attr(self.scale, "aria-label", "Your answer to statement %s" % self.item.get("n"))
        self._draw()

    def _draw(self):
        for i, b in enumerate(self.btns):
            on = self.item.get("v") == i
            b.role = ["cq-opt", "on"] if on else ["cq-opt"]
            if b.visible:
                state.set_control_attr(b, "aria-pressed", "true" if on else "false")
        self.box.classes["answered"] = self.item.get("v") is not None

    def _pick(self, k):
        self.item["v"] = k
        self._draw()
        self.parent.raise_event("x-answer", n=self.item.get("n"))

    @handle("s0", "click")
    def s0_click(self, **event_args):
        self._pick(0)

    @handle("s1", "click")
    def s1_click(self, **event_args):
        self._pick(1)

    @handle("s2", "click")
    def s2_click(self, **event_args):
        self._pick(2)

    @handle("s3", "click")
    def s3_click(self, **event_args):
        self._pick(3)

    @handle("s4", "click")
    def s4_click(self, **event_args):
        self._pick(4)
'''

# ------------------------------------------------------------------------------------------ Items/Bar
FILES["Items/Bar/form_template.html"] = r'''<div class="yb-bar-host">
  <div class="yb-bar">
    <div class="yb-bar-top">
      <anvil-component type="Label" name="name" prop:role='["bar-name"]' bind:text="self.item['name']"></anvil-component>
      <anvil-component type="Label" name="value" prop:role='["bar-value"]'></anvil-component>
    </div>
    <div class="yb-bar-track" anvil:name="track"><span class="yb-bar-fill" anvil:name="fill"></span></div>
    <anvil-component type="Label" name="text" prop:role='["bar-text"]' bind:text="self.item.get('text', '')"></anvil-component>
  </div>
</div>
'''
FILES["Items/Bar/__init__.py"] = r'''from anvil import *

from ._anvil_designer import BarTemplate
from ... import state


class Bar(BarTemplate):
    """One result bar of a check-up. item = {name, value 0..100, text, tone ('low'|'mid'|'high'|'plain')}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        v = max(0, min(100, int(self.item.get("value") or 0)))
        self.value.text = "%d" % v
        self.fill.style["width"] = "%d%%" % max(v, 3)
        self.fill.classes.add("tone-" + (self.item.get("tone") or "plain"))
        state.set_attr(self.track, "role", "img")
        state.set_attr(self.track, "aria-label", "%s: %d out of 100" % (self.item.get("name"), v))
        self.text.visible = bool(self.item.get("text"))
'''

# ------------------------------------------------------------------------------------------ Items/LessonRow
FILES["Items/LessonRow/form_template.html"] = r'''<div class="yb-lr-host">
  <a class="yb-lr" anvil:name="link">
    <span class="yb-lr-tick" anvil:name="tick" aria-hidden="true"><i class="ic ic-check"></i></span>
    <anvil-component type="Label" name="name" prop:role='["lr-name"]' bind:text="self.item['name']"></anvil-component>
    <anvil-component type="Label" name="meta" prop:role='["lr-meta"]'></anvil-component>
  </a>
</div>
'''
FILES["Items/LessonRow/__init__.py"] = r'''from anvil import *

from ._anvil_designer import LessonRowTemplate
from ... import router, state


class LessonRow(LessonRowTemplate):
    """A lesson in a course list. item = {id, name, mins, done, score}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        state.set_attr(self.link, "href", router.href("lesson", i["id"]))
        self.link.classes["done"] = bool(i.get("done"))
        self.meta.text = ("Done, %d of 3 right" % i.get("score", 0)) if i.get("done") else "%d min" % i.get("mins", 3)
'''

# ------------------------------------------------------------------------------------------ Items/CourseBlock
FILES["Items/CourseBlock/form_template.html"] = r'''<div class="yb-course-host">
  <section class="yb-course">
    <div class="yb-course-head">
      <span class="yb-course-n" aria-hidden="true"><anvil-component type="Label" name="n" bind:text="str(self.item['n'])"></anvil-component></span>
      <div>
        <anvil-component type="Label" name="name" prop:role='["course-name"]' bind:text="self.item['name']"></anvil-component>
        <anvil-component type="Label" name="line" prop:role='["course-line"]' bind:text="self.item['line']"></anvil-component>
      </div>
      <anvil-component type="Label" name="count" prop:role='["course-count"]'></anvil-component>
    </div>
    <anvil-component type="RepeatingPanel" name="lessons_panel" prop:item_template="Twoinlove.Items.LessonRow" prop:role='["lr-list"]'></anvil-component>
  </section>
</div>
'''
FILES["Items/CourseBlock/__init__.py"] = r'''from anvil import *

from ._anvil_designer import CourseBlockTemplate
from ... import state


class CourseBlock(CourseBlockTemplate):
    """One course on #learn. item = {n, id, name, line, lessons: [{id, name, mins, done, score}]}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        ls = self.item["lessons"]
        done = len([x for x in ls if x.get("done")])
        self.count.text = "%d of %d" % (done, len(ls))
        self.lessons_panel.items = ls
        state.heading(self.name, 2)
'''

# ------------------------------------------------------------------------------------------ Items/BoxCard
FILES["Items/BoxCard/form_template.html"] = r'''<div class="yb-boxc-host">
  <article class="yb-boxc" anvil:name="card">
    <div class="yb-box-art" anvil:name="art" aria-hidden="true">
      <span class="lid"></span><span class="body"></span><span class="latch"></span><span class="ribbon"></span>
    </div>
    <div class="yb-boxc-tx">
      <anvil-component type="Label" name="title" prop:role='["box-title"]' bind:text="self.item['title']"></anvil-component>
      <anvil-component type="Label" name="status" prop:role='["box-status"]'></anvil-component>
      <anvil-component type="Label" name="lid" prop:role='["box-lid"]' bind:text="self.item['lid_label']"></anvil-component>
    </div>
    <div class="yb-boxc-act">
      <anvil-component type="Button" name="seal_button" prop:text="Seal it" prop:role='["btn", "btn-sm", "btn-primary", "ic-heart"]'></anvil-component>
      <anvil-component type="Button" name="edit_button" prop:text="Edit" prop:role='["btn", "btn-sm", "ic-edit"]'></anvil-component>
      <anvil-component type="Button" name="open_button" prop:text="Open on purpose" prop:role='["btn", "btn-sm", "ic-box"]'></anvil-component>
      <anvil-component type="Button" name="go_button" prop:text="Let it go" prop:role='["btn", "btn-sm", "btn-ghost", "ic-sprout"]'></anvil-component>
    </div>
  </article>
</div>
'''
FILES["Items/BoxCard/__init__.py"] = r'''from anvil import *
import anvil.js

from ._anvil_designer import BoxCardTemplate
from ... import state


class BoxCard(BoxCardTemplate):
    """A box on the Box Room shelf. item = a box dict from BoxRoom.box_dict. Packed boxes can be edited or sealed;
    sealed ones can be opened on purpose (counted) or let go. Changes raise x-changed on the panel."""

    def __init__(self, **properties):
        super().__init__(**properties)
        b = self.item
        self.art.classes.add("c-" + b.get("color", "rose"))
        self.art.classes["sealed"] = bool(b.get("sealed"))
        self.card.classes["sealed"] = bool(b.get("sealed"))
        if b.get("sealed"):
            opened = b.get("opened", 0)
            self.status.text = "Sealed %s%s" % (state.short_date(b.get("sealed_at")),
                                                (", opened %s" % state.plural(opened, "time")) if opened else "")
        else:
            self.status.text = "Packed, not sealed yet"
        self.seal_button.visible = not b.get("sealed")
        self.edit_button.visible = not b.get("sealed")
        self.open_button.visible = bool(b.get("sealed"))

    @handle("seal_button", "click")
    def seal_button_click(self, **event_args):
        if not confirm("Sealing means it stays in the box. Its lid rule: %s." % self.item["lid_label"],
                       title="Seal “%s”?" % self.item["title"],
                       buttons=[("Not yet", False), ("Seal it", True)], role="app-dialog"):
            return
        r = state.call("box_seal", self.item["id"])
        if r:
            self.art.classes["closing"] = True
            state.toast("Sealed. It's in the box now.", "ok")
            anvil.js.window.setTimeout(lambda: self._changed(), 700)

    def _changed(self):
        if self.parent is not None:
            self.parent.raise_event("x-changed")

    @handle("edit_button", "click")
    def edit_button_click(self, **event_args):
        from ...Dialogs.BoxDialog import BoxDialog
        if alert(BoxDialog(box=self.item), buttons=[], role="app-dialog", large=True):
            self._changed()

    @handle("open_button", "click")
    def open_button_click(self, **event_args):
        from ...Dialogs.BoxOpen import BoxOpen
        if not confirm("Your lid rule says: %s. Open it anyway?" % self.item["lid_label"], title="Open on purpose?",
                       buttons=[("Leave it closed", False), ("Open it", True)], role="app-dialog"):
            return
        r = state.call("box_open", self.item["id"])
        if r:
            alert(BoxOpen(box=r["box"]), buttons=[], role="app-dialog", large=True)
            self._changed()

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        if not confirm("The box and everything in it is deleted for good. Nobody can bring it back.",
                       title="Let “%s” go?" % self.item["title"],
                       buttons=[("Keep it", False), ("Let it go", True)], role="app-dialog"):
            return
        if state.call("box_let_go", self.item["id"]):
            state.toast("Let go. Lighter already.", "ok")
            self._changed()
'''

# ------------------------------------------------------------------------------------------ Items/PlanRow
FILES["Items/PlanRow/form_template.html"] = r'''<div class="yb-plan-host">
  <article class="yb-plan" anvil:name="card">
    <div class="yb-plan-tx">
      <a anvil:name="link" class="yb-plan-name"><anvil-component type="Label" name="name" prop:role='["plan-name"]' bind:text="self.item['name']"></anvil-component></a>
      <anvil-component type="Label" name="line" prop:role='["card-line"]' bind:text="self.item['line']"></anvil-component>
      <div class="yb-weeks" anvil:name="weeks" role="img">
        <span anvil:name="w0"></span><span anvil:name="w1"></span><span anvil:name="w2"></span><span anvil:name="w3"></span>
        <span anvil:name="w4"></span><span anvil:name="w5"></span><span anvil:name="w6"></span><span anvil:name="w7"></span>
      </div>
      <anvil-component type="Label" name="streak" prop:role='["card-meta"]'></anvil-component>
    </div>
    <div class="yb-plan-act">
      <anvil-component type="Button" name="tick_button" prop:role='["btn", "btn-sm", "ic-check"]'></anvil-component>
      <anvil-component type="Button" name="remove_button" prop:text="Remove" prop:role='["btn", "btn-sm", "btn-ghost", "btn-icon", "ic-trash"]' prop:tooltip="Remove from the plan"></anvil-component>
    </div>
  </article>
</div>
'''
FILES["Items/PlanRow/__init__.py"] = r'''from anvil import *

from ._anvil_designer import PlanRowTemplate
from ... import router, state


class PlanRow(PlanRowTemplate):
    """One tool in the grow plan with the last 8 weeks as hearts. item = plan dict + {name, line}.
    Ticking this week / removing raises x-changed(item=...) on the panel."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self._draw()

    def _draw(self):
        i = self.item
        state.set_attr(self.link, "href", router.href("tool", i["tool"]))
        for el, w in zip([self.w0, self.w1, self.w2, self.w3, self.w4, self.w5, self.w6, self.w7], i.get("weeks") or []):
            el.classes["on"] = bool(w["on"])
        done = len([w for w in (i.get("weeks") or []) if w["on"]])
        state.set_attr(self.weeks, "aria-label", "Done in %d of the last 8 weeks" % done)
        s = i.get("streak", 0)
        self.streak.text = ("%s in a row" % state.plural(s, "week")) if s > 1 else (
            "Done this week" if i.get("this_week") else "Not yet this week")
        self.tick_button.text = "Done this week" if i.get("this_week") else "We did it this week"
        self.tick_button.role = ["btn", "btn-sm", "ic-check"] + (["btn-primary"] if i.get("this_week") else [])
        state.set_control_attr(self.tick_button, "aria-pressed", "true" if i.get("this_week") else "false")
        self.card.classes["done"] = bool(i.get("this_week"))

    @handle("tick_button", "click")
    def tick_button_click(self, **event_args):
        r = state.call("plan_tick", self.item["id"], not self.item.get("this_week"))
        if r:
            name, line = self.item["name"], self.item["line"]
            self.item = dict(r["item"], name=name, line=line)
            self._draw()
            if self.item.get("this_week"):
                state.toast("Ticked. A heart for this week.", "ok")
            self.parent.raise_event("x-changed", item=self.item)

    @handle("remove_button", "click")
    def remove_button_click(self, **event_args):
        if confirm("Take “%s” out of your grow plan? Its weekly hearts go too." % self.item["name"],
                   buttons=[("Keep it", False), ("Remove", True)], role="app-dialog"):
            if state.call("plan_remove", self.item["id"]):
                self.parent.raise_event("x-changed", item=None)
'''

# ------------------------------------------------------------------------------------------ Items/BaloneyRow (admin)
FILES["Items/BaloneyRow/form_template.html"] = r'''<div class="ui-item ad-fb-item">
  <div class="grow">
    <div class="meta">
      <anvil-component type="Label" name="reason" prop:role='["badge", "badge-brand"]' bind:text="self.item['reason_label']"></anvil-component>
      <a anvil:name="link"><anvil-component type="Label" name="title" prop:role='["strong"]' bind:text="self.item['title']"></anvil-component></a>
      <anvil-component type="Label" name="who" bind:text="self.item['who']"></anvil-component>
      <anvil-component type="Label" name="when"></anvil-component>
    </div>
    <anvil-component type="Label" name="comment" prop:role='["ad-msg"]' bind:text="self.item['comment']"></anvil-component>
    <anvil-component type="TextArea" name="note_box" prop:placeholder="Private note (what you changed, or why it stays)" prop:height="60" bind:text="self.item['note']"></anvil-component>
    <div class="ui-row ad-fb-actions">
      <anvil-component type="Button" name="new_button" prop:text="New" prop:role='["btn", "btn-sm"]'></anvil-component>
      <anvil-component type="Button" name="heard_button" prop:text="Heard" prop:role='["btn", "btn-sm"]'></anvil-component>
      <anvil-component type="Button" name="fixed_button" prop:text="Fixed" prop:role='["btn", "btn-sm"]'></anvil-component>
      <span class="ui-spacer"></span>
      <anvil-component type="Button" name="delete_button" prop:text="Delete" prop:role='["btn", "btn-sm", "btn-danger", "ic-trash"]'></anvil-component>
    </div>
  </div>
</div>
'''
FILES["Items/BaloneyRow/__init__.py"] = r'''from anvil import *

from ._anvil_designer import BaloneyRowTemplate
from ... import state

PAGES = {"knot": "knot", "tool": "tool", "lesson": "lesson", "check": "check", "box": "boxes", "tip": "home"}


class BaloneyRow(BaloneyRowTemplate):
    """Admin -> Baloney: one comment on a piece of advice. Status buttons and Delete raise x-changed."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        self.when.text = state.short_date(i.get("when")) + (" · demo" if i.get("demo") else "")
        if i["kind"] == "card":
            href = "#cards/" + i["ref"].split(":")[0]
        else:
            page = PAGES.get(i["kind"], "home")
            href = "#" + page + ("/" + i["ref"] if page not in ("boxes", "home") else "")
        state.set_attr(self.link, "href", href)
        self.comment.visible = bool(i.get("comment"))
        for status, btn in (("new", self.new_button), ("heard", self.heard_button), ("fixed", self.fixed_button)):
            btn.role = ["btn", "btn-sm", "btn-primary"] if i.get("status") == status else ["btn", "btn-sm"]

    def _status(self, status):
        if state.call("admin_baloney_set", self.item["id"], status, self.note_box.text or ""):
            state.toast("Saved", "ok")
            self.parent.raise_event("x-changed")

    @handle("new_button", "click")
    def new_button_click(self, **event_args):
        self._status("new")

    @handle("heard_button", "click")
    def heard_button_click(self, **event_args):
        self._status("heard")

    @handle("fixed_button", "click")
    def fixed_button_click(self, **event_args):
        self._status("fixed")

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        if confirm("Delete this comment?", buttons=[("Cancel", False), ("Delete", True)], role="app-dialog"):
            if state.call("admin_baloney_delete", self.item["id"]) is not None:
                self.parent.raise_event("x-changed")
'''

# ------------------------------------------------------------------------------------------ Items/HelpLine
FILES["Items/HelpLine/form_template.html"] = r'''<div class="yb-help-host">
  <div class="yb-help">
    <anvil-component type="Label" name="where" prop:role='["help-where"]' bind:text="self.item['where']"></anvil-component>
    <anvil-component type="Label" name="name" prop:role='["help-name"]' bind:text="self.item['name']"></anvil-component>
    <a anvil:name="link" class="yb-help-how"><i class="ic ic-phone"></i><anvil-component type="Label" name="how" bind:text="self.item['how']"></anvil-component></a>
    <anvil-component type="Label" name="note" prop:role='["card-meta"]' bind:text="self.item.get('note', '')"></anvil-component>
  </div>
</div>
'''
FILES["Items/HelpLine/__init__.py"] = r'''from anvil import *

from ._anvil_designer import HelpLineTemplate
from ... import state


class HelpLine(HelpLineTemplate):
    """One help line on #safety. item = {where, name, how, href, note}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        state.set_attr(self.link, "href", self.item.get("href") or "#safety")
        if (self.item.get("href") or "").startswith("http"):
            state.set_attr(self.link, "target", "_blank")
            state.set_attr(self.link, "rel", "noopener")
        self.note.visible = bool(self.item.get("note"))
'''

# ------------------------------------------------------------------------------------------ Components/Baloney
FILES["Components/Baloney/form_template.html"] = r'''---
custom_component: true
properties:
  - name: kind
    type: string
    default_value: ""
  - name: ref
    type: string
    default_value: ""
  - name: title
    type: string
    default_value: ""
---
<div class="yb-bal-host">
  <div class="yb-bal">
    <anvil-component type="Button" name="bal_button" prop:text="Baloney?" prop:role='["btn", "btn-sm", "bal-btn"]' prop:tooltip="Think this advice is baloney? Tell us why"></anvil-component>
    <anvil-component type="Label" name="count_label" prop:role='["bal-count"]'></anvil-component>
  </div>
</div>
'''
FILES["Components/Baloney/__init__.py"] = r'''from anvil import *

from ._anvil_designer import BaloneyTemplate
from ... import state, yb


class Baloney(BaloneyTemplate):
    """The Baloney button, on every piece of advice: "Baloney?" + how many people called it. Pressing it opens
    Dialogs.BaloneyDialog (reason + comment). Properties: kind (knot, tool, lesson, card, check, box, tip),
    ref (the advice's id) and title (shown to admins). The count loads quietly once the page is on screen."""

    def __init__(self, **properties):
        self._kind = ""
        self._ref = ""
        self._title = ""
        self._loaded_for = ""
        super().__init__(**properties)
        self.count_label.text = ""

    @property
    def kind(self):
        return self._kind

    @kind.setter
    def kind(self, value):
        self._kind = value or ""
        self._mine()

    @property
    def ref(self):
        return self._ref

    @ref.setter
    def ref(self, value):
        self._ref = value or ""
        self._mine()
        if getattr(self, "count_label", None) is not None and self._loaded_for:
            self._load()

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        self._title = value or ""

    def _key(self):
        return "%s/%s" % (self._kind, self._ref)

    def _mine(self):
        btn = getattr(self, "bal_button", None)
        if btn is None:
            return
        mine = self._key() in yb.baloney_mine()
        btn.text = "You said baloney" if mine else "Baloney?"
        btn.role = ["btn", "btn-sm", "bal-btn"] + (["said"] if mine else [])

    def _load(self):
        if not self._kind or not self._ref:
            return
        self._loaded_for = self._key()
        r = state.call_quiet("baloney_count", self._kind, self._ref)
        if isinstance(r, dict) and r.get("ok"):
            self._show_count(r["count"])

    def _show_count(self, n):
        self.count_label.text = "" if not n else ("1 person called baloney" if n == 1 else "%d people called baloney" % n)

    @handle("", "show")
    def form_show(self, **event_args):
        self._mine()
        if self._loaded_for != self._key():
            self._load()

    @handle("bal_button", "click")
    def bal_button_click(self, **event_args):
        from ...Dialogs.BaloneyDialog import BaloneyDialog
        n = alert(BaloneyDialog(kind=self._kind, ref=self._ref, title=self._title), buttons=[], role="app-dialog")
        if n is not None and n is not False:
            yb.baloney_add(self._key())
            self._mine()
            self._show_count(n)
            state.toast("Thanks. Baloney noted, and we read every one.", "ok")
'''

# ------------------------------------------------------------------------------------------ Dialogs/BaloneyDialog
FILES["Dialogs/BaloneyDialog/form_template.html"] = r'''<div class="ui yb-dlg">
  <h2 class="dlg-h">Call baloney</h2>
  <anvil-component type="Label" name="about" prop:role='["dlg-sub"]'></anvil-component>
  <p class="small muted">What's off about it?</p>
  <div class="yb-reasons" role="group" aria-label="Why it's baloney">
    <anvil-component type="Button" name="r0" prop:text="Doesn't fit us" prop:role='["reason"]'></anvil-component>
    <anvil-component type="Button" name="r1" prop:text="Too simple for real life" prop:role='["reason"]'></anvil-component>
    <anvil-component type="Button" name="r2" prop:text="I think it's wrong" prop:role='["reason"]'></anvil-component>
    <anvil-component type="Button" name="r3" prop:text="Assumes too much about us" prop:role='["reason"]'></anvil-component>
    <anvil-component type="Button" name="r4" prop:text="Could make things worse" prop:role='["reason"]'></anvil-component>
    <anvil-component type="Button" name="r5" prop:text="Something else" prop:role='["reason"]'></anvil-component>
  </div>
  <label class="ui-field yb-bal-field"><span>Your comment <em>(optional)</em></span>
    <anvil-component type="TextArea" name="comment_box" prop:placeholder="What happened when you tried it, or what would be better?" prop:height="110"></anvil-component>
  </label>
  <p class="small muted">Comments go to the people who write Twoinlove, not to a public wall. Please leave out names and anything that identifies you.</p>
  <anvil-component type="Label" name="error" prop:role='["msg-error"]' prop:visible="false"></anvil-component>
  <div class="ui-row end">
    <anvil-component type="Button" name="cancel_button" prop:text="Cancel" prop:role='["btn", "btn-ghost"]'></anvil-component>
    <anvil-component type="Button" name="send_button" prop:text="Send my baloney" prop:role='["btn", "btn-primary"]'></anvil-component>
  </div>
</div>
'''
FILES["Dialogs/BaloneyDialog/__init__.py"] = r'''from anvil import *
import anvil.server

from ._anvil_designer import BaloneyDialogTemplate
from ... import state

REASONS = ["doesnt-fit", "too-simple", "wrong", "assumes", "worse", "other"]


class BaloneyDialog(BaloneyDialogTemplate):
    """Pick why a piece of advice is baloney and (optionally) say more. Closes with the new count, or None."""

    def __init__(self, kind, ref, title, **properties):
        super().__init__(**properties)
        self.kind, self.ref, self.advice = kind, ref, title
        self.about.text = "On “%s”. Honest pushback makes the advice better." % (title or "this advice")
        self.reason = None
        self.btns = [self.r0, self.r1, self.r2, self.r3, self.r4, self.r5]
        state.set_control_attr(self.comment_box, "aria-label", "Your comment")
        self._draw()

    def _draw(self):
        for k, b in zip(REASONS, self.btns):
            on = k == self.reason
            b.role = ["reason", "on"] if on else ["reason"]
            state.set_control_attr(b, "aria-pressed", "true" if on else "false")

    def _pick(self, i):
        self.reason = REASONS[i]
        self.error.visible = False
        self._draw()

    @handle("r0", "click")
    def r0_click(self, **event_args):
        self._pick(0)

    @handle("r1", "click")
    def r1_click(self, **event_args):
        self._pick(1)

    @handle("r2", "click")
    def r2_click(self, **event_args):
        self._pick(2)

    @handle("r3", "click")
    def r3_click(self, **event_args):
        self._pick(3)

    @handle("r4", "click")
    def r4_click(self, **event_args):
        self._pick(4)

    @handle("r5", "click")
    def r5_click(self, **event_args):
        self._pick(5)

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        if self.reason is None:
            self.error.text = "Pick one of the reasons above."
            self.error.visible = True
            return
        self.send_button.enabled = False
        try:
            r = anvil.server.call("baloney_send", self.kind, self.ref, self.advice, self.reason,
                                  self.comment_box.text or "")
        finally:
            self.send_button.enabled = True
        if isinstance(r, dict) and r.get("ok"):
            self.raise_event("x-close-alert", value=r["count"])
        else:
            self.error.text = (r or {}).get("error") or "That didn't work."
            self.error.visible = True
'''

# ------------------------------------------------------------------------------------------ Dialogs/BoxDialog
FILES["Dialogs/BoxDialog/form_template.html"] = r'''<div class="ui yb-dlg">
  <anvil-component type="Label" name="heading" prop:role='["dlg-title"]' prop:text="Pack a box"></anvil-component>
  <p class="muted small">There's no undo for the past. You can name it, keep what it taught you, and agree how it's allowed back out.</p>
  <label class="ui-field"><span>1. Name it <em>(a short label for the box)</em></span>
    <anvil-component type="TextBox" name="title_box" prop:placeholder="The missed birthday dinner"></anvil-component>
  </label>
  <label class="ui-field"><span>2. What goes in the box</span>
    <anvil-component type="TextArea" name="what_box" prop:placeholder="What happened, and how it felt. Say it once, fully." prop:height="120"></anvil-component>
  </label>
  <label class="ui-field"><span>3. What we keep from it <em>(optional)</em></span>
    <anvil-component type="TextArea" name="keep_box" prop:placeholder="What it taught us, what we do differently now." prop:height="80"></anvil-component>
  </label>
  <div class="ui-field"><span id="yb-lid-cap">4. The lid rule</span>
    <div class="yb-lids" role="group" aria-labelledby="yb-lid-cap">
      <anvil-component type="Button" name="l0" prop:text="Only together, by appointment" prop:role='["reason"]'></anvil-component>
      <anvil-component type="Button" name="l1" prop:text="At our weekly check-in, nowhere else" prop:role='["reason"]'></anvil-component>
      <anvil-component type="Button" name="l2" prop:text="Only with a counsellor in the room" prop:role='["reason"]'></anvil-component>
      <anvil-component type="Button" name="l3" prop:text="Sealed for good" prop:role='["reason"]'></anvil-component>
    </div>
  </div>
  <div class="ui-field"><span id="yb-col-cap">Box colour</span>
    <div class="yb-colors" role="group" aria-labelledby="yb-col-cap">
      <anvil-component type="Button" name="c0" prop:text="Rose" prop:role='["swatch", "c-rose"]'></anvil-component>
      <anvil-component type="Button" name="c1" prop:text="Plum" prop:role='["swatch", "c-plum"]'></anvil-component>
      <anvil-component type="Button" name="c2" prop:text="Lilac" prop:role='["swatch", "c-lilac"]'></anvil-component>
      <anvil-component type="Button" name="c3" prop:text="Blush" prop:role='["swatch", "c-blush"]'></anvil-component>
    </div>
  </div>
  <p class="small muted">Only you can see your boxes. Never put in a box something that is still happening, or anything that makes you afraid: see Safety.</p>
  <anvil-component type="Label" name="error" prop:role='["msg-error"]' prop:visible="false"></anvil-component>
  <div class="ui-row end">
    <anvil-component type="Button" name="cancel_button" prop:text="Cancel" prop:role='["btn", "btn-ghost"]'></anvil-component>
    <anvil-component type="Button" name="save_button" prop:text="Pack the box" prop:role='["btn", "btn-primary", "ic-box"]'></anvil-component>
  </div>
</div>
'''
FILES["Dialogs/BoxDialog/__init__.py"] = r'''from anvil import *
import anvil.server

from ._anvil_designer import BoxDialogTemplate
from ... import state

LIDS = ["together", "checkin", "counsellor", "forever"]
COLORS = ["rose", "plum", "lilac", "blush"]


class BoxDialog(BoxDialogTemplate):
    """Pack a new box, or edit a packed (not yet sealed) one. Closes with the saved box, or None."""

    def __init__(self, box=None, **properties):
        super().__init__(**properties)
        self.box_id = None
        self.lid = None
        self.color = "rose"
        if isinstance(box, dict):
            self.box_id = box.get("id")
            self.title_box.text = box.get("title", "")
            self.what_box.text = box.get("what", "")
            self.keep_box.text = box.get("keep", "")
            self.lid = box.get("lid")
            self.color = box.get("color", "rose")
            self.heading.text = "Edit the box"
            self.save_button.text = "Save the box"
        state.heading(self.heading, 2)
        state.set_control_attr(self.title_box, "aria-label", "Name it")
        state.set_control_attr(self.what_box, "aria-label", "What goes in the box")
        state.set_control_attr(self.keep_box, "aria-label", "What we keep from it")
        self._draw()

    def _draw(self):
        for k, b in zip(LIDS, [self.l0, self.l1, self.l2, self.l3]):
            b.role = ["reason", "on"] if k == self.lid else ["reason"]
            state.set_control_attr(b, "aria-pressed", "true" if k == self.lid else "false")
        for k, b in zip(COLORS, [self.c0, self.c1, self.c2, self.c3]):
            b.role = ["swatch", "c-" + k] + (["on"] if k == self.color else [])
            state.set_control_attr(b, "aria-pressed", "true" if k == self.color else "false")

    def _set_lid(self, i):
        self.lid = LIDS[i]
        self._draw()

    def _set_color(self, i):
        self.color = COLORS[i]
        self._draw()

    @handle("l0", "click")
    def l0_click(self, **event_args):
        self._set_lid(0)

    @handle("l1", "click")
    def l1_click(self, **event_args):
        self._set_lid(1)

    @handle("l2", "click")
    def l2_click(self, **event_args):
        self._set_lid(2)

    @handle("l3", "click")
    def l3_click(self, **event_args):
        self._set_lid(3)

    @handle("c0", "click")
    def c0_click(self, **event_args):
        self._set_color(0)

    @handle("c1", "click")
    def c1_click(self, **event_args):
        self._set_color(1)

    @handle("c2", "click")
    def c2_click(self, **event_args):
        self._set_color(2)

    @handle("c3", "click")
    def c3_click(self, **event_args):
        self._set_color(3)

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        data = {"title": self.title_box.text or "", "what": self.what_box.text or "", "keep": self.keep_box.text or "",
                "lid": self.lid, "color": self.color}
        self.save_button.enabled = False
        try:
            r = anvil.server.call("box_save", data, self.box_id)
        finally:
            self.save_button.enabled = True
        if isinstance(r, dict) and r.get("ok"):
            self.raise_event("x-close-alert", value=r["box"])
        else:
            self.error.text = (r or {}).get("error") or "That didn't work."
            self.error.visible = True
'''

# ------------------------------------------------------------------------------------------ Dialogs/BoxOpen
FILES["Dialogs/BoxOpen/form_template.html"] = r'''<div class="ui yb-dlg yb-open">
  <anvil-component type="Label" name="heading" prop:role='["dlg-title"]'></anvil-component>
  <anvil-component type="Label" name="meta" prop:role='["card-meta"]'></anvil-component>
  <div class="yb-letter">
    <anvil-component type="Label" name="what" prop:role='["letter"]'></anvil-component>
  </div>
  <div anvil:name="keep_part">
    <h3>What we keep from it</h3>
    <anvil-component type="Label" name="keep" prop:role='["para"]'></anvil-component>
  </div>
  <p class="small muted">Read it, notice what you feel, then close the lid again. Opening a box on purpose is fine; pulling it out mid-fight is the thing the lid rule is for.</p>
  <div class="ui-row end">
    <anvil-component type="Button" name="close_button" prop:text="Close the lid" prop:role='["btn", "btn-primary", "ic-box"]'></anvil-component>
  </div>
</div>
'''
FILES["Dialogs/BoxOpen/__init__.py"] = r'''from anvil import *

from ._anvil_designer import BoxOpenTemplate
from ... import state


class BoxOpen(BoxOpenTemplate):
    """A sealed box, opened on purpose: what's inside and what was kept from it."""

    def __init__(self, box, **properties):
        super().__init__(**properties)
        self.heading.text = box["title"]
        state.heading(self.heading, 2)
        self.meta.text = "Sealed %s · opened %s · lid rule: %s" % (
            state.short_date(box.get("sealed_at")), state.plural(box.get("opened", 0), "time"), box.get("lid_label", ""))
        self.what.text = box.get("what", "")
        self.keep.text = box.get("keep", "")
        self.keep_part.visible = bool(box.get("keep"))

    @handle("close_button", "click")
    def close_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=True)
'''

# ------------------------------------------------------------------------------------------ Components/Timer
FILES["Components/Timer/form_template.html"] = r'''---
custom_component: true
properties:
  - name: minutes
    type: number
    default_value: 20
  - name: label
    type: string
    default_value: ""
---
<div class="yb-timer-host">
  <div class="yb-timer">
    <div class="yb-ring-box" anvil:dom-node="ring"></div>
    <div class="yb-timer-side">
      <anvil-component type="Label" name="caption" prop:role='["timer-cap"]'></anvil-component>
      <div class="ui-row">
        <anvil-component type="Button" name="start_button" prop:text="Start" prop:role='["btn", "btn-primary", "ic-play"]'></anvil-component>
        <anvil-component type="Button" name="reset_button" prop:text="Reset" prop:role='["btn", "btn-ghost", "ic-refresh"]'></anvil-component>
      </div>
      <anvil-component type="Label" name="done_label" prop:role='["msg-note"]' prop:visible="false"></anvil-component>
    </div>
  </div>
</div>
'''
FILES["Components/Timer/__init__.py"] = r'''from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import TimerTemplate


class Timer(TimerTemplate):
    """A countdown ring (YB.timer in yb-kit.js) for the time-out, the stress-reducing talk and check-ins.
    Properties: minutes, label (the line next to it). Built when shown, destroyed when hidden."""

    def __init__(self, **properties):
        self._minutes = 20
        self._label = ""
        self.engine = None
        super().__init__(**properties)
        self.caption.text = self._label

    @property
    def minutes(self):
        return self._minutes

    @minutes.setter
    def minutes(self, value):
        self._minutes = max(1, int(value or 20))

    @property
    def label(self):
        return self._label

    @label.setter
    def label(self, value):
        self._label = value or ""
        cap = getattr(self, "caption", None)
        if cap is not None:
            cap.text = self._label

    def _done(self):
        self.start_button.text = "Start"
        self.start_button.role = ["btn", "btn-primary", "ic-play"]
        self.done_label.text = "Time. Come back gently, and start with something kind."
        self.done_label.visible = True

    @handle("", "show")
    def form_show(self, **event_args):
        if self.engine is None:
            self.engine = window.YB.timer(self.dom_nodes["ring"], self._minutes * 60, anvil.js.report_exceptions(self._done))

    @handle("", "hide")
    def form_hide(self, **event_args):
        if self.engine is not None:
            self.engine.destroy()
            self.engine = None

    @handle("start_button", "click")
    def start_button_click(self, **event_args):
        if self.engine is None:
            return
        if self.engine.running():
            self.engine.pause()
            self.start_button.text = "Start"
            self.start_button.role = ["btn", "btn-primary", "ic-play"]
        else:
            self.done_label.visible = False
            self.engine.start()
            self.start_button.text = "Pause"
            self.start_button.role = ["btn", "ic-pause"]

    @handle("reset_button", "click")
    def reset_button_click(self, **event_args):
        if self.engine is not None:
            self.engine.reset()
        self.done_label.visible = False
        self.start_button.text = "Start"
        self.start_button.role = ["btn", "btn-primary", "ic-play"]
'''

# ------------------------------------------------------------------------------------------ Components/Breath
FILES["Components/Breath/form_template.html"] = r'''---
custom_component: true
properties: []
---
<div class="yb-breath-host">
  <div class="yb-breath" anvil:name="box">
    <div class="yb-breath-heart" aria-hidden="true"><svg viewBox="0 0 64 64"><path d="M32 54C14 42 8 33 8 25 8 18 13.5 13 20 13c4.8 0 9 2.7 12 7.2C35 15.7 39.2 13 44 13c6.5 0 12 5 12 12 0 8-6 17-24 29z"/></svg></div>
    <div class="yb-breath-words" aria-hidden="true"><span class="in">Breathe in through the nose</span><span class="out">Long, slow breath out</span></div>
    <anvil-component type="Button" name="go_button" prop:text="Start breathing" prop:role='["btn", "btn-primary", "ic-play"]'></anvil-component>
    <p class="small muted">In for about 4 seconds, out for about 6. Five or six rounds is enough to feel it.</p>
  </div>
</div>
'''
FILES["Components/Breath/__init__.py"] = r'''from anvil import *

from ._anvil_designer import BreathTemplate


class Breath(BreathTemplate):
    """A breathing pacer: a heart that grows on the in-breath and shrinks on the long out-breath (CSS only)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.on = False

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        self.on = not self.on
        self.box.classes["on"] = self.on
        self.go_button.text = "Stop" if self.on else "Start breathing"
        self.go_button.role = ["btn", "ic-pause"] if self.on else ["btn", "btn-primary", "ic-play"]
'''

# ------------------------------------------------------------------------------------------ Components/Vine
FILES["Components/Vine/form_template.html"] = r'''---
custom_component: true
properties:
  - name: level
    type: number
    default_value: 0
---
<div class="yb-vine-host">
  <div class="yb-vine" anvil:name="box" role="img">
    <svg viewBox="0 0 200 240" aria-hidden="true">
      <path class="pot" d="M62 206h76l-8 30H70z"/>
      <path class="stem a" d="M100 206C92 170 116 150 100 118S84 66 100 30"/>
      <path class="stem b" d="M100 206C110 172 84 150 100 118S118 66 100 30"/>
      <g class="lf" style="--i:1"><path d="M100 188c-14-2-22-10-24-20 12 0 22 6 24 20z"/></g>
      <g class="lf" style="--i:2"><path d="M100 176c14-2 22-10 24-20-12 0-22 6-24 20z"/></g>
      <g class="lf" style="--i:3"><path d="M98 156c-14-2-22-10-24-20 12 0 22 6 24 20z"/></g>
      <g class="lf" style="--i:4"><path d="M102 142c14-2 22-10 24-20-12 0-22 6-24 20z"/></g>
      <g class="lf ht" style="--i:5"><path d="M74 118c-6-4-9-7-9-11 0-3 2-5 5-5 2 0 3 1 4 3 1-2 2-3 4-3 3 0 5 2 5 5 0 4-3 7-9 11z"/></g>
      <g class="lf" style="--i:6"><path d="M98 112c-14-2-22-10-24-20 12 0 22 6 24 20z"/></g>
      <g class="lf" style="--i:7"><path d="M102 98c14-2 22-10 24-20-12 0-22 6-24 20z"/></g>
      <g class="lf ht" style="--i:8"><path d="M128 84c-6-4-9-7-9-11 0-3 2-5 5-5 2 0 3 1 4 3 1-2 2-3 4-3 3 0 5 2 5 5 0 4-3 7-9 11z"/></g>
      <g class="lf" style="--i:9"><path d="M98 72c-14-2-22-10-24-20 12 0 22 6 24 20z"/></g>
      <g class="lf" style="--i:10"><path d="M102 58c14-2 22-10 24-20-12 0-22 6-24 20z"/></g>
      <g class="lf ht big" style="--i:11"><path d="M100 34c-12-8-18-14-18-21 0-6 4-10 10-10 4 0 7 2 8 6 1-4 4-6 8-6 6 0 10 4 10 10 0 7-6 13-18 21z"/></g>
    </svg>
  </div>
</div>
'''
FILES["Components/Vine/__init__.py"] = r'''from anvil import *
import anvil.js

from ._anvil_designer import VineTemplate
from ... import state


class Vine(VineTemplate):
    """Two stems growing together in a pot: each heart ticked in the grow plan adds a leaf (11 = in full bloom).
    Property level (0..11). Leaves show by CSS (--lvl against each leaf's --i)."""

    def __init__(self, **properties):
        self._level = 0
        super().__init__(**properties)
        self._draw()

    @property
    def level(self):
        return self._level

    @level.setter
    def level(self, value):
        self._level = max(0, min(11, int(value or 0)))
        self._draw()

    def _draw(self):
        box = getattr(self, "box", None)
        if box is None:
            return
        anvil.js.get_dom_node(box).style.setProperty("--lvl", str(self._level))
        state.set_attr(box, "aria-label", "Your vine has %d of 11 leaves" % self._level)
'''

# ------------------------------------------------------------------------------------------ Components/BoxHero (landing)
FILES["Components/BoxHero/form_template.html"] = r'''---
custom_component: true
properties: []
---
<div class="yb-hero-host">
  <div class="yb-hero-art" aria-hidden="true">
    <svg viewBox="0 0 420 400" class="yb-hero-svg">
      <g class="vines">
        <path class="vine v1" pathLength="100" d="M210 250C170 220 150 180 175 140S240 100 230 60C222 30 196 26 186 44"/>
        <path class="vine v2" pathLength="100" d="M210 250C250 220 270 180 245 140S180 100 190 60C198 30 224 26 234 44"/>
        <path class="bloom" d="M210 72c-16-11-24-19-24-28 0-8 5-13 12-13 5 0 9 3 12 8 3-5 7-8 12-8 7 0 12 5 12 13 0 9-8 17-24 28z"/>
        <path class="leaf l1" d="M178 168c-18 0-28-8-32-20 16-2 28 6 32 20z"/>
        <path class="leaf l2" d="M244 128c18 0 28-8 32-20-16-2-28 6-32 20z"/>
      </g>
      <g class="notes">
        <g class="note n1"><rect x="-58" y="-20" width="116" height="40" rx="8"/><text y="6" text-anchor="middle">that thing in 2019</text></g>
        <g class="note n2"><rect x="-64" y="-20" width="128" height="40" rx="8"/><text y="6" text-anchor="middle">the missed birthday</text></g>
        <g class="note n3"><rect x="-50" y="-20" width="100" height="40" rx="8"/><text y="6" text-anchor="middle">what was said</text></g>
      </g>
      <g class="box">
        <rect class="body" x="110" y="250" width="200" height="120" rx="14"/>
        <path class="heart" d="M210 330c-14-9-21-16-21-24 0-7 5-11 11-11 4 0 8 2 10 6 2-4 6-6 10-6 6 0 11 4 11 11 0 8-7 15-21 24z"/>
        <g class="lid"><rect x="98" y="226" width="224" height="34" rx="12"/><rect class="ribbon" x="198" y="226" width="24" height="34"/></g>
      </g>
    </svg>
  </div>
</div>
'''
FILES["Components/BoxHero/__init__.py"] = r'''from anvil import *

from ._anvil_designer import BoxHeroTemplate


class BoxHero(BoxHeroTemplate):
    """The landing's one authored moment: three notes from the past drop into a heart box, the lid closes, and two
    vines grow out from behind it and twine into a heart. Pure SVG + CSS (app.css "hero"); the finished picture
    is the static state, so it shows even if animations are off."""

    def __init__(self, **properties):
        super().__init__(**properties)
'''


def main():
    for rel, text in FILES.items():
        path = os.path.join(ROOT, "client_code", *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(text.encode("utf-8"))
    print("wrote %d files" % len(FILES))


if __name__ == "__main__":
    sys.exit(main())
