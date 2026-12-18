/* yb-kit.js: Twoinlove's content engine for the Python side (client_code/yb.py wraps it).
   The content itself is window.YB_DATA (yb-data.js, built by tools/build_content.py from content/*.json).
   Every YB.json.* function returns a JSON string, so Python always gets plain dicts and lists.
   Also: YB.timer (the countdown ring for the time-out, stress talk and check-in widgets). */
(function () {
  'use strict';
  var YB = window.YB = window.YB || {};
  var D = function () { return window.YB_DATA || { KNOTS: [], TOOLS: [], DECKS: [], COURSES: [], CHECKS: [], AREAS: [], TOOL_CATS: [] }; };
  var J = function (x) { return JSON.stringify(x == null ? null : x); };

  YB.CAT_NAMES = {
    talk: 'Talk better', repair: 'Repair after a fight', closeness: 'Closeness', everyday: 'Everyday life',
    past: 'The past, in boxes', solo: 'On your own'
  };
  YB.AREA_ICONS = {
    talk: 'chat', fights: 'bolt', trust: 'lock', close: 'heart', money: 'coin', home: 'home', family: 'users',
    change: 'refresh', self: 'user', safety: 'shield'
  };
  YB.CAT_ICONS = { talk: 'chat', repair: 'bandage', closeness: 'heart', everyday: 'calendar', past: 'box', solo: 'user' };

  function byId(list) { var o = {}; (list || []).forEach(function (x) { o[x.id] = x; }); return o; }
  var cache = {};
  function idx(name) {
    var d = D();
    if (!cache[name] || cache[name].src !== d[name]) cache[name] = { src: d[name], by: byId(d[name]) };
    return cache[name].by;
  }
  function areaName(id) { var a = (D().AREAS || []).filter(function (x) { return x.id === id; })[0]; return a ? a.name : id; }
  function lessons() {
    var out = [];
    (D().COURSES || []).forEach(function (c) { (c.lessons || []).forEach(function (l, i) { out.push({ l: l, c: c, i: i }); }); });
    return out;
  }
  function toolCard(t) { return t ? { id: t.id, name: t.name, line: t.line, cat: t.cat, cat_name: YB.CAT_NAMES[t.cat] || t.cat, time: t.time, who: t.who, icon: YB.CAT_ICONS[t.cat] || 'heart' } : null; }
  function knotCard(k) { return k ? { id: k.id, name: k.name, line: k.line, area: k.area, area_name: areaName(k.area), urgent: !!k.urgent, icon: YB.AREA_ICONS[k.area] || 'heart' } : null; }

  YB.json = {
    meta: function () {
      var d = D();
      var areas = (d.AREAS || []).map(function (a) {
        return { id: a.id, name: a.name, icon: YB.AREA_ICONS[a.id] || 'heart', n: (d.KNOTS || []).filter(function (k) { return k.area === a.id; }).length };
      });
      var cats = (d.TOOL_CATS || []).map(function (c) {
        return { id: c, name: YB.CAT_NAMES[c] || c, icon: YB.CAT_ICONS[c] || 'heart', n: (d.TOOLS || []).filter(function (t) { return t.cat === c; }).length };
      });
      return J({ areas: areas, cats: cats, knots: (d.KNOTS || []).length, tools: (d.TOOLS || []).length,
        lessons: lessons().length, decks: (d.DECKS || []).length, cards: (d.DECKS || []).reduce(function (n, x) { return n + x.cards.length; }, 0),
        checks: (d.CHECKS || []).length, ready: !!window.YB_DATA });
    },
    knots: function (area) {
      return J((D().KNOTS || []).filter(function (k) { return !area || k.area === area; }).map(knotCard));
    },
    knot: function (id) {
      var k = idx('KNOTS')[id];
      if (!k) return J(null);
      var t = idx('TOOLS');
      var out = JSON.parse(JSON.stringify(k));
      out.area_name = areaName(k.area);
      out.icon = YB.AREA_ICONS[k.area] || 'heart';
      out.tool_cards = (k.tools || []).map(function (x) { return toolCard(t[x]); }).filter(Boolean);
      out.same_area = (D().KNOTS || []).filter(function (o) { return o.area === k.area && o.id !== k.id; }).map(knotCard);
      out.lessons = lessons().filter(function (x) { return (k.tools || []).indexOf(x.l.try) >= 0; }).slice(0, 3)
        .map(function (x) { return { id: x.l.id, name: x.l.name, course: x.c.name, mins: x.l.mins }; });
      return J(out);
    },
    tools: function (cat) {
      return J((D().TOOLS || []).filter(function (t) { return !cat || t.cat === cat; }).map(toolCard));
    },
    tool: function (id) {
      var t = idx('TOOLS')[id];
      if (!t) return J(null);
      var out = JSON.parse(JSON.stringify(t));
      out.cat_name = YB.CAT_NAMES[t.cat] || t.cat;
      out.icon = YB.CAT_ICONS[t.cat] || 'heart';
      out.knots = (D().KNOTS || []).filter(function (k) { return (k.tools || []).indexOf(t.id) >= 0; }).map(knotCard);
      out.lessons = lessons().filter(function (x) { return x.l.try === t.id; })
        .map(function (x) { return { id: x.l.id, name: x.l.name, course: x.c.name, mins: x.l.mins }; });
      return J(out);
    },
    tool_cards: function (idsJson) {
      var t = idx('TOOLS');
      return J(JSON.parse(idsJson || '[]').map(function (x) { return toolCard(t[x]); }).filter(Boolean));
    },
    knot_cards: function (idsJson) {
      var k = idx('KNOTS');
      return J(JSON.parse(idsJson || '[]').map(function (x) { return knotCard(k[x]); }).filter(Boolean));
    },
    courses: function () {
      return J((D().COURSES || []).map(function (c) {
        return { id: c.id, name: c.name, line: c.line, lessons: (c.lessons || []).map(function (l) { return { id: l.id, name: l.name, mins: l.mins, key: l.key }; }) };
      }));
    },
    lesson: function (id) {
      var all = lessons();
      for (var i = 0; i < all.length; i++) {
        if (all[i].l.id === id) {
          var out = JSON.parse(JSON.stringify(all[i].l));
          out.course = { id: all[i].c.id, name: all[i].c.name };
          out.number = all[i].i + 1;
          out.of = all[i].c.lessons.length;
          out.next = all[i + 1] ? { id: all[i + 1].l.id, name: all[i + 1].l.name, course: all[i + 1].c.name } : null;
          out.prev = all[i - 1] ? { id: all[i - 1].l.id, name: all[i - 1].l.name } : null;
          out.try_card = toolCard(idx('TOOLS')[out.try]);
          return J(out);
        }
      }
      return J(null);
    },
    checks: function () {
      return J((D().CHECKS || []).map(function (c) { return { id: c.id, name: c.name, line: c.line, time: c.time, kind: c.kind, n: (c.items || []).length }; }));
    },
    check: function (id) { return J(idx('CHECKS')[id] || null); },
    decks: function () {
      return J((D().DECKS || []).map(function (d) { return { id: d.id, name: d.name, line: d.line, n: d.cards.length }; }));
    },
    deck: function (id) { return J(idx('DECKS')[id] || null); },
    /* the card of the day: the same card all day, for everyone */
    today: function (dayNumber) {
      var all = [];
      (D().DECKS || []).forEach(function (d) { d.cards.forEach(function (c, i) { all.push({ deck: d.id, deck_name: d.name, n: i, text: c }); }); });
      if (!all.length) return J(null);
      var k = Math.abs(Math.floor(dayNumber * 2654435761) % all.length);
      return J(all[k]);
    },
    search: function (q) {
      q = String(q || '').toLowerCase().replace(/[^a-z0-9' ]+/g, ' ').trim();
      if (q.length < 2) return J([]);
      var words = q.split(/\s+/).filter(function (w) { return w.length > 1; }).map(function (w) { return w.replace(/(ing|ed|es|s)$/, '') || w; });
      function score(fields) {
        var s = 0;
        words.forEach(function (w) {
          fields.forEach(function (f) { var t = (f[0] || '').toLowerCase(); if (t.indexOf(w) >= 0) s += f[1]; });
        });
        return s;
      }
      var out = [];
      (D().KNOTS || []).forEach(function (k) {
        var s = score([[k.name, 6], [(k.tags || []).join(' '), 5], [k.line, 3], [(k.signs || []).join(' '), 2], [k.under, 1]]);
        if (s) out.push({ type: 'knot', id: k.id, name: k.name, line: k.line, score: s + 1, label: areaName(k.area) });
      });
      (D().TOOLS || []).forEach(function (t) {
        var s = score([[t.name, 6], [(t.tags || []).join(' '), 5], [t.line, 3], [t.why, 1]]);
        if (s) out.push({ type: 'tool', id: t.id, name: t.name, line: t.line, score: s, label: 'Tool' });
      });
      lessons().forEach(function (x) {
        var s = score([[x.l.name, 5], [x.l.key, 3], [(x.l.read || []).join(' '), 1]]);
        if (s) out.push({ type: 'lesson', id: x.l.id, name: x.l.name, line: x.l.key, score: s - 1, label: 'Lesson' });
      });
      out.sort(function (a, b) { return b.score - a.score; });
      return J(out.slice(0, 24));
    }
  };

  /* A countdown ring in `el`: YB.timer(el, seconds, onDone) -> {start, pause, reset, destroy}. */
  YB.timer = function (el, seconds, onDone) {
    var total = Math.max(1, seconds | 0), left = total, t = null, last = 0;
    el.innerHTML = '<svg viewBox="0 0 120 120" class="yb-ring" aria-hidden="true"><circle cx="60" cy="60" r="52" class="bg"/>' +
      '<circle cx="60" cy="60" r="52" class="fg" pathLength="100"/></svg><div class="yb-ring-time" role="timer" aria-live="off"></div>';
    var fg = el.querySelector('.fg'), label = el.querySelector('.yb-ring-time');
    function draw() {
      var m = Math.floor(left / 60), s = Math.ceil(left % 60);
      if (s === 60) { m += 1; s = 0; }
      label.textContent = m + ':' + (s < 10 ? '0' : '') + s;
      fg.style.strokeDashoffset = String(100 - 100 * left / total);
    }
    function tick() {
      var now = Date.now();
      left = Math.max(0, left - (now - last) / 1000);
      last = now;
      draw();
      if (left <= 0) { stop(); el.classList.add('done'); if (onDone) onDone(); }
    }
    function stop() { if (t) { clearInterval(t); t = null; } el.classList.remove('running'); }
    draw();
    return {
      start: function () { if (t || left <= 0) return; last = Date.now(); t = setInterval(tick, 250); el.classList.add('running'); },
      pause: function () { stop(); },
      reset: function () { stop(); left = total; el.classList.remove('done'); draw(); },
      running: function () { return !!t; },
      destroy: function () { stop(); el.innerHTML = ''; }
    };
  };

  /* Leave fast (Safety page): replace this page in the history, so Back doesn't return here. */
  YB.quickExit = function () { try { window.location.replace('https://www.google.com/search?q=weather'); } catch (e) { window.location.href = 'https://www.google.com'; } };
})();
