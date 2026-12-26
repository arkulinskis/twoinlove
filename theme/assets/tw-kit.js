/* tw-kit.js: the parts of Twoinlove that work only in this browser (New Dawn round, 2026-12-26). No server calls here.
   TW.draft.look(text)       -> JSON: what a hurt sentence contains (blame, mind reading, a "sorry, but") or danger
   TW.draft.build(json)      -> the person's own words put in a calmer order (nothing is invented)
   TW.ics(json)              -> downloads a calendar file; titles stay neutral on purpose (shared family calendars)
   TW.printDeck(cards, size) -> cards to cut and fold, 2 x 2 on A4 or Letter; TW.printReview() -> the therapist's pack
   TW.pause.*                -> the break from an argument, kept in this tab only (sessionStorage)
   TW.copy(text)             -> the clipboard, true or false */
(function () {
  'use strict';
  var TW = window.TW = window.TW || {};
  var J = JSON.stringify;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  // ------------------------------------------------------------------ repair drafts: rules, not a language model
  // Words about violence, threats or fear. The answer to these is never a nicer sentence.
  var WHO = '(?:you|he|she|they|him|her|them|my (?:partner|husband|wife|boyfriend|girlfriend))';
  var DANGER = [
    /\b(?:you|he|she|they|i)(?:'ve|'d| have| had| has| just| even| nearly| almost)* (?:hit|punch(?:ed)?|slap(?:ped)?|kick(?:ed)?|chok(?:e|ed)|strangl(?:e|ed)|beat|shov(?:e|ed)|push(?:ed)?|burn(?:ed|t)?|bit|grabb(?:ed)) (?:me|you|him|her|them|(?:my|your|his|her|their) (?:arm|neck|throat|face|hair|wrists?)|the (?:kids?|children|dog|cat))\b(?! away| aside)/i,
    /\b(?:physically hurt|hurts?) (?:me|you|him|her|them)? ?(?:physically|on purpose with)\b|\bphysically (?:hurt|attack|harm)/i,
    /\b(?:hits|punches|slaps|kicks|chokes|strangles|beats|shoves|pushes|grabs) me\b(?! away| aside)/i,
    /\b(?:afraid|scared|frightened|terrified) (?:of (?:you|him|her|them)\b(?! (?:leaving|dying|going|getting|not|walking|losing|falling))|for (?:my life|my safety|the (?:kids|children)))/i,
    /\b(?:afraid|scared|frightened|terrified) (?:to|of) (?:say(?:ing)? no|speak(?:ing)?|com(?:e|ing) home|go(?:ing)? home|leav(?:e|ing))\b/i,
    /\bthreat(?:en|ens|ened|ening)\b(?! to (?:end|break up|divorce))/i,
    /\b(?:kill|murder) (?:me|you|him|her|them|myself|yourself|himself|herself|us)\b/i,
    /\b(?:hands?|fingers?) (?:on|around|round) my (?:neck|throat)\b/i,
    /\b(?:forced|forces|forcing|made|makes) me (?:to )?(?:have sex|sleep with|do it|touch|undress)\b|\b(?:rape[ds]?|raping)\b/i,
    /\b(?:gun|knife|weapon)\b/i,
    /\b(?:locked|locks|lock) me (?:in|out|up)\b/i,
    new RegExp('\\b' + WHO + " (?:won't|wont|will not|doesn't|does not|don't|do not|didn't|never) (?:let|lets|allow|allows) me (?:out|leave|go|see|have (?:any )?money|work|talk to|call|use my)\\b", 'i'),
    new RegExp('\\b' + WHO + ' (?:track|tracks|tracked|follow|follows|followed|stalk|stalks|stalked) me\\b', 'i'),
    new RegExp('\\b' + WHO + ' (?:check|checks|checked|go through|goes through|went through) my (?:phone|messages|location)\\b', 'i'),
    /\b(?:hurt|harm|kill) (?:myself|yourself)\b|\bsuicid/i,
    /\bor (?:else|you'll regret|you will regret|you'll be sorry)\b/i
  ];
  // [kind, pattern, what it does to the other person, what to do instead]
  var RULES = [
    ['always', /\byou (?:always|never|constantly|keep)\b[^.!?\n]*/i, '"Always" and "never" invite the other person to look for the one exception.', 'Name one time instead, the most recent.'],
    ['label', /\byou(?:'re| are) (?:so |such an? |just |being |a |an |really |completely |totally )*(?:lazy|selfish|cold|crazy|childish|impossible|useless|pathetic|dramatic|too sensitive|sensitive|jerk|idiot|narcissist|liar|baby|child|hopeless|stupid|mean|toxic|needy|controlling)\b[^.!?\n]*/i, 'This says what the other person is. Nobody can fix that by tonight.', 'Say what they did, as a camera would have seen it.'],
    ['mind', /\byou (?:don't|do not|didn't|did not|clearly don't|obviously don't) (?:even )?(?:care|love me|want me|respect me|think about me)\b[^.!?\n]*|\byou (?:just )?(?:want|wanted|like|love) to (?:hurt|annoy|punish|embarrass)[^.!?\n]*/i, 'This is a guess about what goes on inside them.', 'Keep the guess as your fear: "I start to think that..."'],
    ['but', /\b(?:sorry|apologi[sz]e)\b[^.!?\n]*\bbut\b[^.!?\n]*/i, 'After "but", the apology is hard to hear.', 'Stop after your own part. The other thing can wait for its own talk.'],
    ['iffy', /\bsorry (?:if|that) you(?:'re| are| were| feel| felt| got| took)?[^.!?\n]*/i, 'This is sorry about their reaction, not about what happened.', 'Say what you did: "I\'m sorry I..."'],
    ['should', /\byou (?:should|need to|have to|ought to|must|could at least)\b[^.!?\n]*/i, 'An order is easy to refuse, even when it\'s fair.', 'Ask for one thing they could say yes to.'],
    ['ultimatum', /\b(?:i'm done|i am done|i want a divorce|i'll leave|i'm leaving|it's over|we're over)\b[^.!?\n]*/i, 'If you mean this, it deserves a calm talk of its own. If you don\'t, it will be remembered.', 'Leave it out of this message, or say it on purpose another day.'],
    ['why', /\bwhy (?:do|did|can't|don't|are|would) you\b[^.!?\n]*/i, '"Why do you" usually sounds like a charge, so people defend themselves.', 'Say what you missed instead of asking for a reason.'],
    ['others', /\b(?:everyone|everybody|my (?:mother|mum|mom|friends?|sister|brother)|even the kids) (?:says?|thinks?|agrees?|knows?)\b[^.!?\n]*/i, 'Now they\'re facing a crowd.', 'Speak only for yourself.']
  ];
  var FEEL = ['hurt', 'lonely', 'alone', 'sad', 'angry', 'tired', 'exhausted', 'worried', 'ashamed', 'embarrassed', 'disappointed', 'overwhelmed',
    'unimportant', 'invisible', 'ignored', 'jealous', 'frustrated', 'stressed', 'guilty', 'anxious', 'rejected', 'unloved', 'let down', 'left out', 'scared', 'afraid', 'stupid', 'small'];
  function sentences(t) { return (t.match(/[^.!?\n]+[.!?]*/g) || []).map(function (s) { return s.trim(); }).filter(Boolean); }
  function cut(s) { s = s.trim(); return s.length > 90 ? s.slice(0, 87).replace(/\s+\S*$/, '') + '...' : s; }
  function straight(t) { return String(t || '').replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"'); }

  TW.draft = {
    danger: function (text) { var t = straight(text); return DANGER.some(function (r) { return r.test(t); }); },
    look: function (text) {
      var t = straight(text).trim();
      if (TW.draft.danger(t)) return J({ danger: true, notes: [], feel: '', part: '', ask: '' });
      var notes = [], used = {};
      RULES.forEach(function (r) {
        var m = t.match(r[1]);
        if (!m) return;
        if (r[0] === 'but' && used.iffy) return;
        used[r[0]] = 1;
        notes.push({ kind: r[0], quote: cut(m[0]), why: r[2], instead: r[3] });
      });
      // the person's own words that already do the job: a feeling, their part, a wish
      var feel = '', part = '', ask = '';
      var f = FEEL.filter(function (w) { return new RegExp("\\bi(?:'m| am| was| feel| felt| get| got)(?: \\w+){0,3} " + w + '\\b', 'i').test(t); });
      if (f.length) feel = f.slice(0, 2).join(' and ');
      sentences(t).forEach(function (s) {
        var m;
        if (!part && (m = s.match(/\b(?:i(?:'m| am) sorry(?: that)?(?: for)? (?:i )?|i (?:shouldn't|should not) have )([^.!?]*)/i)) && !/^(?:if|you)\b/i.test(m[1]))
          part = cut(s.replace(/[,;]?\s*\bbut\b.*$/i, '').replace(/[.!?]+$/, ''));
        if (!ask && (m = s.match(/\bi (?:want|need|wish|would like|'d like)(?: you)?(?: to)? [^.!?]*/i))) ask = cut(m[0]);
      });
      return J({ danger: false, notes: notes, feel: feel, part: part, ask: ask });
    },
    build: function (json) {
      var p = JSON.parse(json), out = [];
      function end(s) { s = s.trim(); return /[.!?]$/.test(s) ? s : s + '.'; }
      function low(s) { s = s.trim(); return /^(?:I\b|I')/.test(s) ? s : s.charAt(0).toLowerCase() + s.slice(1); }
      function up(s) { s = s.trim(); return s.charAt(0).toUpperCase() + s.slice(1); }
      var name = (p.name || '').trim(), moment = (p.moment || '').trim().replace(/^when\s+/i, ''), feel = (p.feel || '').trim().replace(/^(?:i felt|i feel|i was|i'm)\s+/i, '');
      if (moment && feel) out.push(end('When ' + low(moment).replace(/[.!?]+$/, '') + ', I felt ' + low(feel)));
      else if (moment) out.push(end('I keep thinking about when ' + low(moment)));
      else if (feel) out.push(end('I feel ' + low(feel)));
      if ((p.part || '').trim()) out.push(end(up(p.part)));
      if ((p.ask || '').trim()) out.push(end(/^i\b/i.test(p.ask.trim()) || /\?$/.test(p.ask.trim()) ? up(p.ask) : "What I'd like is " + low(p.ask)));
      var t = out.join(' ');
      if (name && t) t = name + ', ' + (/^(?:I\b|I')/.test(t) ? t : t.charAt(0).toLowerCase() + t.slice(1));
      return t;
    }
  };

  // while the private safety check is open nothing may leave this device (session_guard looks at the class)
  TW.quiet = function (on) { document.documentElement.classList.toggle('tl-quiet', !!on); };

  // ------------------------------------------------------------------ clipboard + files
  TW.copy = function (text) {
    text = String(text || '');
    var a = document.createElement('textarea');
    a.value = text; a.setAttribute('readonly', ''); a.style.cssText = 'position:fixed;left:-99px;top:0;width:1px;height:1px;opacity:0';
    var host = document.querySelector('.anvil-modal-content') || document.body, old = document.activeElement;
    host.appendChild(a); a.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    a.remove();
    if (old && old.focus) old.focus({ preventScroll: true });
    if (!ok && navigator.clipboard) { navigator.clipboard.writeText(text).catch(function () {}); ok = true; }
    return ok;
  };
  function save(name, text, type) {
    var u = URL.createObjectURL(new Blob([text], { type: type })), a = document.createElement('a');
    a.href = u; a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(u); }, 4000);
  }

  // ------------------------------------------------------------------ calendar files (local time, no server, no invites)
  function two(n) { return (n < 10 ? '0' : '') + n; }
  function stamp(d) { return d.getFullYear() + two(d.getMonth() + 1) + two(d.getDate()) + 'T' + two(d.getHours()) + two(d.getMinutes()) + '00'; }
  var DAYS = ['SU', 'MO', 'TU', 'WE', 'TH', 'FR', 'SA'];
  TW.icsText = function (o, now) {
    now = now ? new Date(now) : new Date();
    var d;
    if (o.at) d = new Date(o.at);
    else {
      var hm = o.time.split(':');
      for (var i = 0; i < 8; i++) {   // the next chosen day whose time is still ahead
        d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + i, +hm[0], +hm[1]);
        if (o.days.indexOf(DAYS[d.getDay()]) >= 0 && d > now) break;
      }
    }
    var id = Math.random().toString(36).slice(2) + Date.now().toString(36);
    var utc = now.toISOString().replace(/[-:]/g, '').replace(/\.\d+/, '');
    var L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Calendar file//EN', 'CALSCALE:GREGORIAN', 'BEGIN:VEVENT', 'UID:' + id,
      'DTSTAMP:' + utc, 'DTSTART:' + stamp(d), 'DURATION:PT' + (o.minutes || 10) + 'M',
      'SUMMARY:' + String(o.title || 'Ten minutes').replace(/([,;\\])/g, '\\$1')];
    if (o.days) L.push('RRULE:FREQ=WEEKLY;BYDAY=' + o.days.join(','));
    if (o.alarm) L.push('BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + (o.title || 'Ten minutes'), 'TRIGGER:PT0M', 'END:VALARM');
    L.push('END:VEVENT', 'END:VCALENDAR', '');
    return L.join('\r\n');
  };
  TW.ics = function (json) { var o = JSON.parse(json); save(o.file || 'ten-minutes.ics', TW.icsText(o), 'text/calendar'); return true; };

  // ------------------------------------------------------------------ the pause: this tab only
  var PK = 'tw-pause';
  TW.pause = {
    get: function () { try { return sessionStorage.getItem(PK) || ''; } catch (e) { return ''; } },
    set: function (until) { try { until ? sessionStorage.setItem(PK, String(until)) : sessionStorage.removeItem(PK); } catch (e) { /* private mode: the clock still runs on this page */ } },
    clock: function (ms) { var d = new Date(+ms); return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }); },
    at: function (hhmm) { var p = hhmm.split(':'), n = new Date(), d = new Date(n.getFullYear(), n.getMonth(), n.getDate(), +p[0], +p[1]); if (d <= n) d.setDate(d.getDate() + 1); return +d; }
  };

  // ------------------------------------------------------------------ printing
  function printHtml(html, page, cls) {
    var old = document.querySelector('.tw-print'); if (old) old.remove();
    var st = document.getElementById('tw-page') || document.head.appendChild(Object.assign(document.createElement('style'), { id: 'tw-page' }));
    st.textContent = '@page { size: ' + page + '; margin: ' + (cls === 'cards' ? '0' : '16mm') + '; }';
    var box = document.createElement('div');
    box.className = 'tw-print ' + cls; box.innerHTML = html;
    document.body.appendChild(box);
    document.documentElement.classList.add('tw-printing');
    function done() { document.documentElement.classList.remove('tw-printing'); box.remove(); st.textContent = ''; window.removeEventListener('afterprint', done); }
    window.addEventListener('afterprint', done);
    return box;
  }
  var HEART = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#b0146b" d="M12 21C5 16.4 2 12.9 2 9.1 2 6.2 4.2 4 7 4c2 0 3.7 1 5 2.8C13.3 5 15 4 17 4c2.8 0 5 2.2 5 5.1 0 3.8-3 7.3-10 11.9z"/></svg>';
  /* A piece is 88 mm wide and 124 mm tall. Fold it in half along the dotted line: a card of 88 x 62 mm with the
     set's name on the front (printed upside down, so it stands right after folding) and the question on the back. */
  TW.deckHtml = function (cards, size) {
    var out = '', n = cards.length;
    for (var i = 0; i < n; i += 4) {
      out += '<section class="tw-sheet ' + (size === 'letter' ? 'letter' : 'a4') + '"><div class="tw-pieces">';
      cards.slice(i, i + 4).forEach(function (c, k) {
        out += '<div class="tw-piece"><div class="tw-front"><div>' + HEART + '<b>' + esc(c.set) + '</b></div></div>' +
          '<div class="tw-back"><p>' + esc(c.q) + '</p><small>' + (i + k + 1) + '</small></div></div>';
      });
      out += '</div><p class="tw-how">Cut along the solid lines, fold along the dotted ones. Sheet ' + (i / 4 + 1) + ' of ' + Math.ceil(n / 4) + '. twoinlove.yourupskill.com</p></section>';
    }
    return out;
  };
  TW.printDeck = function (json, size, dry) {
    printHtml(TW.deckHtml(JSON.parse(json), size), size === 'letter' ? 'letter portrait' : 'A4 portrait', 'cards');
    if (!dry) setTimeout(function () { window.print(); }, 60);
    return true;
  };

  /* The review pack: every tool as the app shows it, with boxes to tick. It is a form for a professional to fill in;
     it says nowhere that anyone has reviewed anything. */
  TW.printReview = function (dry, size) {
    var D = window.YB_DATA || {}, ticks = ['Accurate', 'Safe for most couples', 'Clear about when to stop', 'Source fits the claim', 'Change it (see note)'];
    function boxes() { return '<p class="tw-ticks">' + ticks.map(function (t) { return '<span>' + t + '</span>'; }).join('') + '</p><p class="tw-note">Note:</p>'; }
    var h = '<h1>Twoinlove: review pack</h1><p>For a licensed couples therapist, psychologist or social worker. The app is self-help for adults of 25 and over. ' +
      'No professional has reviewed it yet. Please judge each tool as you would for a client who reads it alone at home.</p>' +
      '<table><tr><th>Full name</th><td></td></tr><tr><th>Profession</th><td></td></tr><tr><th>Licence number and who issued it</th><td></td></tr><tr><th>Date of the review</th><td></td></tr>' +
      '<tr><th>May we show your name, profession, licence and date in the app?</th><td>Yes / No. Signature:</td></tr></table>' +
      '<h2>Please look at these first</h2>' +
      [['Is this safe for you? (Safety)', 'Twelve warning signs, no score. It never says someone is safe, never suggests couple exercises or couples therapy, and points to help lines.'],
       ['Pause for arguments (#pause)', 'A break of 20 minutes or more. The return time is a proposal, only this device knows about it, and the partner is never contacted.'],
       ['Repair drafts (#draft)', 'Rules point out blame, mind reading and "sorry, but". Words about fear, threats or violence stop the draft and point to Safety.'],
       ['Answer apart (#apart)', 'Two linked people answer the same question. Neither sees the other\'s answer until both are in. Anyone can skip.'],
       ['Finding a therapist (#therapist)', 'How to choose, what a first session is like, typical costs with sources, official registers.']]
        .map(function (x) { return '<article><h3>' + esc(x[0]) + '</h3><p>' + esc(x[1]) + '</p>' + boxes() + '</article>'; }).join('') + '<h2>The tools</h2>';
    (D.TOOLS || []).forEach(function (t, i) {
      h += '<article><h3>' + (i + 1) + '. ' + esc(t.name) + '</h3><p>' + esc(t.line) + ' (' + esc(t.time) + ')</p><ol>' + t.steps.map(function (s) { return '<li>' + esc(s) + '</li>'; }).join('') + '</ol>' +
        '<p><b>Watch out for:</b> ' + esc(t.watch) + '</p><p><b>Why it works:</b> ' + esc(t.why) + '</p><p class="tw-src">' + esc(t.source) + '</p>' + boxes() + '</article>';
    });
    printHtml(h, size === 'letter' ? 'letter portrait' : 'A4 portrait', 'review');
    if (!dry) setTimeout(function () { window.print(); }, 60);
    return true;
  };
})();
