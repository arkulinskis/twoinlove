/* For screenshots of member pages: sign up a fresh account and add one item. Resolves to window.SEED.
   Extend it so every member page has something to show (the app's own main objects). */
(async function () {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 30000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  function type(input, value) {
    input.focus(); input.value = value;
    input.dispatchEvent(new Event('input', { bubbles: true })); input.dispatchEvent(new Event('change', { bubbles: true }));
  }
  try {
    if (location.hash !== '#auth/signup') window.UI_READY = false;
    location.hash = '#auth/signup';
    await until(() => window.UI_READY && $$('.au-card input').length >= 3, 'sign-up');
    const inputs = $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]');
    type(inputs[0], 'Sam Rivera'); type(inputs[1], 'shots' + Date.now() + '@example.com'); type(inputs[2], 'Hb-' + Math.random().toString(36).slice(2) + '-Kq7');
    const tick = $('.au-card input[type=checkbox]'); if (tick && !tick.checked) tick.click();
    $$('.anvil-role-btn-block button').find((b) => /Create account/.test(b.textContent)).click();
    await until(() => location.hash === '#home' && window.UI_READY, 'home', 60000);
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const go = async (h, ready) => { if (location.hash !== h) window.UI_READY = false; location.hash = h; await until(() => window.UI_READY && location.hash === h && ready(), h, 30000); await sleep(300); };
    const btn = (sel, text) => $$(sel + ' button').find((b) => b.textContent.trim() === text);
    await go('#home', () => $('.hm-partner input'));
    type($('.hm-partner input'), 'Alexandria-Maximiliana');
    btn('.hm-partner', 'Save').click(); await sleep(1500);
    for (const t of ['time-out', 'soft-startup', 'stress-talk']) {
      await go('#tool/' + t, () => btn('.tl-actions', 'Add to my grow plan'));
      btn('.tl-actions', 'Add to my grow plan').click();
      await until(() => $('.tl-actions a') && $('.tl-actions a').offsetParent, 'added ' + t);
    }
    await go('#plan', () => $$('.yb-plan').length === 3);
    $('.yb-plan .anvil-role-ic-check button').click(); await sleep(1500);
    await go('#boxes', () => btn('.bx-head', 'Pack a box'));
    btn('.ui-empty', 'Show me an example box').click();
    await until(() => $$('.yb-boxc').length === 1, 'example box');
    const pack = async (title, what, lid, color) => {
      btn('.bx-head', 'Pack a box').click();
      await until(() => $('.yb-dlg .yb-lids'), 'box dialog');
      type($('.yb-dlg input'), title); type($$('.yb-dlg textarea')[0], what);
      btn('.yb-dlg', lid).click(); btn('.yb-dlg', color).click();
      btn('.yb-dlg', 'Pack the box').click();
      await until(() => !$('.yb-dlg'), 'box saved');
      await sleep(800);
    };
    await pack('The whole thing with your mother at Christmas dinner and what was said in the car afterwards',
               'Supercalifragilisticexpialidociousunbrokenwordthatgoesonandonwithoutanyspaces at all.', 'Sealed for good', 'Lilac');
    await pack('Paris', 'You left me at the station.', 'Only together, by appointment', 'Blush');
    btn('.yb-boxc', 'Seal it').click();
    await until(() => btn('.anvil-modal-content', 'Seal it'), 'seal confirm');
    btn('.anvil-modal-content', 'Seal it').click(); await sleep(2000);
    window.SEED = { home: '#home' };
    return window.SEED;
  } catch (e) {
    return { error: String(e && e.message || e) };
  }
})();
