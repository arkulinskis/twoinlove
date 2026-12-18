/* The main user journey, run inside the real app (Anvil App Server) by tools/ui_test.py through tools/live/drive.mjs.
   Resolves to {ok, log}. Keep log lines ASCII (the Windows console). ADD THE APP'S OWN JOURNEYS HERE as you build
   features: every page reached, every main button pressed, the result checked on screen. */
(async function () {
  const log = [], t0 = Date.now();
  const say = (m) => log.push(((Date.now() - t0) / 1000).toFixed(1) + 's ' + m);
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 20000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => Array.from(document.querySelectorAll(s));
  const byText = (sel, text) => $$(sel).find((e) => e.textContent.trim().replace(/\s+/g, ' ') === text);
  async function click(sel, text) {
    const el = await until(() => (text ? byText(sel, text) : $(sel)), sel + (text ? ' "' + text + '"' : ''));
    el.scrollIntoView({ block: 'center' });
    el.click();
    return el;
  }
  function type(input, value) {
    input.focus();
    input.value = value;
    input.dispatchEvent(new Event('input', { bubbles: true }));
    input.dispatchEvent(new Event('change', { bubbles: true }));
  }
  async function page(hash, ready, what) {
    if (location.hash !== hash) window.UI_READY = false;  // the old page stays until the router runs
    location.hash = hash;
    await until(() => window.UI_READY && location.hash === hash && ready(), what || hash, 30000);
    await sleep(300);
  }
  const ok = (cond, msg) => { if (!cond) throw new Error('FAILED: ' + msg); say('ok   ' + msg); };

  try {
    // ---- landing (visitors): the hero and the "what's going on?" lookup
    await page('#landing', () => $('.lp-hero') && $('.yb-hero-svg'), 'landing');
    ok($('.lp-hero a[href="#auth/signup"]'), 'landing: hero with a sign-up link');
    ok($('.ui-header .ui-btn.primary'), 'landing: Get started in the header');
    ok(/knots/.test($('.anvil-role-lp-counts').textContent), 'landing: the content counts line');
    type($('.yb-lp-search input'), 'money');
    await click('.yb-lp-search button', 'Find our knot');
    await until(() => location.hash === '#knots/s/money' && window.UI_READY && $$('.yb-card').length, 'knots search results', 30000);
    ok($$('.yb-card').length >= 1, 'landing: the lookup finds knots about money');

    // ---- a knot page + the Baloney button (works signed out)
    await page('#knot/never-listen', () => $('.kt-title') && $('.anvil-role-bal-btn'), 'knot page');
    ok($$('.yb-step').length >= 2 && $('.kt-myth') && $('.kt-motto'), 'knot: steps, myth and the box/grow motto');
    const balBefore = $('.anvil-role-bal-count').textContent;
    await click('.anvil-role-bal-btn button');
    await until(() => $('.yb-dlg .yb-reasons'), 'baloney dialog');
    await click('.yb-dlg button', 'Too simple for real life');
    type($('.yb-dlg textarea'), 'Flow test: we tried it and it was not enough');
    await click('.yb-dlg button', 'Send my baloney');
    await until(() => !$('.yb-dlg') && /called baloney/.test($('.anvil-role-bal-count').textContent) && $('.anvil-role-bal-count').textContent !== balBefore, 'baloney counted');
    ok($('.anvil-role-bal-btn.anvil-role-said'), 'baloney: sent, counted and marked as said');

    // ---- a tool with a timer
    await page('#tool/time-out', () => $('.yb-timer'), 'tool page');
    ok($('.yb-ring .fg') && /20:00/.test($('.yb-ring-time').textContent), 'tool: the 20-minute time-out timer');

    // ---- a check-up: answer everything, see the results
    await page('#check/horsemen', () => $$('.yb-cq').length >= 10, 'check-up');
    for (const q of $$('.yb-cq')) q.querySelectorAll('.anvil-role-cq-opt button')[1].click();
    await sleep(300);
    await click('.ck-bar button', 'Show my results');
    await until(() => $$('.yb-bar').length >= 4, 'check-up results');
    ok($$('.yb-bar').length === 4, 'check-up: four horsemen scored as bars');

    // ---- a lesson with its quiz
    await page('#lesson/bids', () => $$('.yb-quiz').length, 'lesson');
    for (const q of $$('.yb-quiz')) q.querySelector('.anvil-role-quiz-opt button').click();
    await until(() => $$('.anvil-role-quiz-why').filter((e) => e.offsetParent).length === $$('.yb-quiz').length, 'quiz answered');
    ok(true, 'lesson: every quiz question explains its answer');

    // ---- talk cards
    await page('#cards', () => $('.cd-card') && $('.anvil-role-cd-text').textContent.length > 5, 'cards');
    const first = $('.anvil-role-cd-text').textContent;
    await click('.cd-controls button', 'Next card');
    await until(() => $('.anvil-role-cd-text').textContent !== first, 'next card');
    ok(true, 'cards: Next card shows another question');

    // ---- members-only page sends visitors to sign in, then back
    await page('#plan', () => true);
    await until(() => window.UI_READY && $$('.au-card input').length >= 2, 'redirected to sign in');
    ok(true, 'a members-only page asks visitors to sign in');

    // ---- sign up
    await click('.au-card .ui-seg button', 'Create account');
    await until(() => $$('.au-card input[type=password]').length && $$('.au-card input').filter((i) => i.offsetParent).length >= 3, 'sign-up form');
    const inputs = $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]').filter((i) => i.offsetParent);
    type(inputs[0], 'Flow Tester'); type(inputs[1], 'flow' + Date.now() + '@example.com'); type(inputs[2], 'Hb-' + Math.random().toString(36).slice(2) + '-Kq7');
    const tick = $('.au-card input[type=checkbox]');
    if (tick && !tick.checked) tick.click();
    await click('.anvil-role-btn-block button', 'Create account');
    await until(() => location.hash === '#plan' && window.UI_READY && $('.pl-head'), 'back on the page they wanted', 40000);
    ok(true, 'sign-up: signed in and sent on to the page they asked for');
    ok($('.anvil-role-avatar button') && /FT/.test($('.anvil-role-avatar button').textContent), 'header: account button with initials');

    // ---- home: the partner's name
    await page('#home', () => $('.hm-today-card'), 'home');
    ok($('.anvil-role-today-text').textContent.length > 10, "home: today's small thing");
    type($('.hm-partner input'), 'Sam');
    await click('.hm-partner button', 'Save');
    await until(() => !$('.hm-partner') || !$('.hm-partner').offsetParent, 'partner saved');
    ok(true, "home: the partner's name is saved");

    // ---- grow plan: add a tool, tick this week
    await page('#tool/time-out', () => $('.tl-actions'), 'tool page (member)');
    await click('.tl-actions button', 'Add to my grow plan');
    await until(() => $('.tl-actions a') && $('.tl-actions a').offsetParent, 'added to plan');
    await page('#plan', () => $$('.yb-plan').length === 1, 'plan');
    $('.yb-plan .anvil-role-ic-check button').click();
    await until(() => $('.yb-weeks span.on'), 'week ticked');
    ok(/This week: 1 of 1/.test(document.body.textContent), 'plan: ticking this week fills a heart');

    // ---- the Box Room: pack a box, seal it, open it on purpose
    await page('#boxes', () => $('.bx-head') && $('.bx-head button'), 'boxes');
    await click('.bx-head button', 'Pack a box');
    await until(() => $('.yb-dlg .yb-lids'), 'box dialog');
    type($('.yb-dlg input'), 'Flow test box');
    type($$('.yb-dlg textarea')[0], 'The thing we keep bringing up.');
    await click('.yb-dlg button', 'At our weekly check-in, nowhere else');
    await click('.yb-dlg button', 'Plum');
    await click('.yb-dlg button', 'Pack the box');
    await until(() => !$('.yb-dlg') && $$('.yb-boxc').length === 1, 'box packed');
    await click('.yb-boxc button', 'Seal it');
    await click('.anvil-modal-content button', 'Seal it');
    await until(() => $('.yb-boxc.sealed'), 'box sealed');
    ok($('.yb-box-art.c-plum'), 'boxes: packed in plum and sealed');
    await click('.yb-boxc button', 'Open on purpose');
    await click('.anvil-modal-content button', 'Open it');
    await until(() => $('.yb-open'), 'box open dialog');
    ok(/The thing we keep/.test($('.yb-open').textContent), 'boxes: opening on purpose shows what is inside');
    await click('.yb-open button', 'Close the lid');
    await until(() => !$('.yb-open'), 'box closed');

    // ---- profile: change the name
    await page('#profile', () => $('.pf-grid'), 'profile');
    type($('.pf-grid input'), 'Flow Tester Two');
    await click('.pf-grid .anvil-role-btn-primary button', 'Save');
    await until(() => /Flow Tester Two/.test($('.pf-head').textContent), 'name saved');
    ok(true, 'profile: name saved');

    // ---- light / dark switch in the account menu
    await click('.anvil-role-avatar button');
    await click('.ui-menu .ui-seg button', 'Dark');
    ok(document.documentElement.classList.contains('ui-dark'), 'menu: Dark switches the theme');
    await click('.ui-menu .ui-seg button', 'Auto');

    // ---- sign out
    await click('.ui-menu button', 'Sign out');
    await until(() => location.hash === '#landing' && window.UI_READY && $('.ui-header .ui-btn.primary'), 'signed out');
    ok(true, 'sign out: back to the landing page as a visitor');

    say('PASSED');
    return { ok: true, log: log };
  } catch (e) {
    say(String(e && e.message || e));
    return { ok: false, log: log };
  }
})();
