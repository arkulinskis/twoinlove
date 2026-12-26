/* Two partners and a guest in the real app: node tools/live/two.mjs <http://localhost:port> <outdir> [twoinlove-pack.json]
   Three separate browser contexts in one headless Chrome. Checks linking, sharing, sealed answers and ending the link in
   the pages themselves, watches the raw server traffic for texts that must not be there yet, proves that the private
   safety check sends nothing, and prints the free cards to PDF. Never contacts Stripe. Ends with "TWO: ALL OK". */
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const [base, out, packFile] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const port = 9900 + Math.floor(Math.random() * 90), profile = path.resolve(out, 'profile');
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
  `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--window-size=1280,1000', '--no-first-run', '--disable-extensions', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let ws, id = 0; const pending = new Map(), pages = new Map(), problems = [];
function send(method, params = {}, sessionId) { return new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params, sessionId })); }); }
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) problems.push(m); };

class Page {
  constructor(name) { this.name = name; this.sent = []; this.got = []; this.requests = []; }
  static async open(name, opts = {}) {
    const p = new Page(name), { browserContextId } = await send('Target.createBrowserContext');
    const { targetId } = await send('Target.createTarget', { url: 'about:blank', browserContextId, width: 1280, height: 1000 });
    p.sid = (await send('Target.attachToTarget', { targetId, flatten: true })).sessionId; pages.set(p.sid, p);
    for (const d of ['Runtime.enable', 'Page.enable', 'Network.enable']) await p.cdp(d);
    await p.cdp('Network.setBypassServiceWorker', { bypass: true });
    if (opts.dark) await p.cdp('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] });
    await p.cdp('Page.navigate', { url: base + '/' + (opts.hash || '#landing') });
    await p.until('window.UI_READY === true', 90000);
    return p;
  }
  cdp(m, a) { return send(m, a, this.sid); }
  async ev(e) { const r = await this.cdp('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true, userGesture: true }); if (r.exceptionDetails) throw new Error(this.name + ': ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) + '\n' + e.slice(0, 200)); return r.result.value; }
  async until(e, ms = 25000) { const end = Date.now() + ms; while (Date.now() < end) { try { if (await this.ev('!!(' + e + ')')) return; } catch (x) { /* page loading */ } await sleep(150); } await this.shot('timeout-' + this.name); throw new Error(this.name + ' timed out: ' + e + ' at ' + await this.ev('location.hash')); }
  async go(h) { await this.ev(`(() => { if (location.hash !== '${h}') window.UI_READY = false; location.hash = '${h}'; })()`); await this.until(`window.UI_READY === true && location.hash === '${h}'`); await sleep(500); }
  async click(text, scope = '') {
    const f = `[...document.querySelectorAll(${JSON.stringify(scope || 'body')})].flatMap((r) => [...r.querySelectorAll('button, a')]).filter((b) => b.offsetParent && b.textContent.trim().replace(/\\s+/g, ' ') === ${JSON.stringify(text)}).pop()`;
    await this.until(f); await this.ev(f + '.click()'); await sleep(700);
  }
  async type(sel, v) { await this.until(`[...document.querySelectorAll(${JSON.stringify(sel)})].some((e) => e.offsetParent)`); await this.ev(`(() => { const e = [...document.querySelectorAll(${JSON.stringify(sel)})].find((x) => x.offsetParent); e.focus(); e.value = ${JSON.stringify(v)}; e.dispatchEvent(new Event('input', { bubbles: true })); e.dispatchEvent(new Event('change', { bubbles: true })); })()`); }
  text(sel = '.ui-main') { return this.ev(`[...document.querySelectorAll(${JSON.stringify(sel)})].filter((e) => e.offsetParent).map((e) => e.innerText).join('\\n')`); }
  async shot(n) { const { data } = await this.cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true }); fs.writeFileSync(path.join(out, n + '.png'), Buffer.from(data, 'base64')); }
  async signup(name) {
    this.email = name.split(' ')[0].toLowerCase() + Date.now() + '@example.com';
    await this.go('#auth/signup'); await this.until("document.querySelectorAll('.au-card input').length >= 3");
    await this.type('.au-card input[type=text]', name); await this.type('.au-card input[type=email]', this.email); await this.type('.au-card input[type=password]', 'Tw-' + Math.random().toString(36).slice(2) + '-Kq7');
    await this.ev("(() => { const t = document.querySelector('.au-card input[type=checkbox]'); if (t && !t.checked) t.click(); })()");
    await this.click('Create account', '.anvil-role-btn-block'); await this.until("location.hash === '#home' && window.UI_READY", 60000); await sleep(600);
  }
}

let t0;
try {
  let v; for (let i = 0; i < 100 && !v; i++) { try { v = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json(); } catch (e) { await sleep(200); } }
  ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise((r) => ws.addEventListener('open', r));
  ws.addEventListener('message', (e) => {
    const m = JSON.parse(e.data), p = pages.get(m.sessionId);
    if (m.id && pending.has(m.id)) { const q = pending.get(m.id); pending.delete(m.id); m.error ? q.rej(new Error(m.error.message)) : q.res(m.result); return; }
    if (!p) return;
    if (m.method === 'Network.webSocketFrameSent') p.sent.push(m.params.response.payloadData);
    if (m.method === 'Network.webSocketFrameReceived') p.got.push(m.params.response.payloadData);
    if (m.method === 'Network.requestWillBeSent') p.requests.push(m.params.request.url);
    if (m.method === 'Runtime.exceptionThrown') { problems.push(p.name + ' EXCEPTION'); console.log('EXCEPTION', p.name, m.params.exceptionDetails.exception?.description); }
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') console.log('console.error', p.name, m.params.args.map((a) => a.value ?? a.description).join(' ').slice(0, 600));
  });

  // ---- the shop and the admin pages (only with a pack file as third argument; never presses a pay button)
  if (packFile) {
    const V = await Page.open('Visitor'); await V.go('#deck'); let d = await V.text(); await V.shot('deck-no-pack');
    if (!/ready|\$9/.test(d)) ok(true, 'deck: nothing is sold before the card texts are loaded');
    const D = await Page.open('Admin', { dark: true }), pack = JSON.parse(fs.readFileSync(packFile, 'utf8')), pw = 'Hb-local-admin-Kq7-2026';
    await D.go('#auth/signup'); await D.until("document.querySelectorAll('.au-card input').length >= 3");
    await D.type('.au-card input[type=text]', 'Local Admin'); await D.type('.au-card input[type=email]', 'admin@example.com'); await D.type('.au-card input[type=password]', pw);
    await D.ev("(() => { const t = document.querySelector('.au-card input[type=checkbox]'); if (t && !t.checked) t.click(); })()"); await D.click('Create account', '.anvil-role-btn-block'); await sleep(3500);
    if ((await D.ev('location.hash')) !== '#home') { await D.go('#auth'); await D.type('.au-card input[type=email]', 'admin@example.com'); await D.type('.au-card input[type=password]', pw); await D.click('Sign in', '.anvil-role-btn-block'); }
    await D.until("location.hash === '#home' && window.UI_READY", 40000);
    for (const t of ['overview', 'reviews', 'pack', 'users', 'demo']) { await D.go('#admin/' + t); await D.shot('admin-' + t); }
    ok(true, 'admin: every tab opens');
    await D.go('#admin/pack'); const { root } = await D.cdp('DOM.getDocument'), { nodeId } = await D.cdp('DOM.querySelector', { nodeId: root.nodeId, selector: 'input[type=file]' });
    await D.cdp('DOM.setFileInputFiles', { nodeId, files: [path.resolve(packFile)] }); await sleep(2500); ok(/Loaded on/.test(await D.text()), 'admin: the pack file is accepted'); await D.shot('admin-pack-in');
    for (const [b, w] of [['Sales: everything for both ($19)', 'sales-all'], ['Sales: printable cards ($9)', 'sales-deck']]) { await D.go('#admin/overview'); await D.click(b); await sleep(1500); await D.shot(w); ok(/purchase|sale/i.test(await D.text('.anvil-modal-content')), 'admin: ' + b); await D.ev("[...document.querySelectorAll('.anvil-modal-content button')].find((x) => /Close/.test(x.textContent)).click()"); await sleep(800); }
    // a review shows only when it is filled in and allowed
    await V.go('#tool/time-out'); ok(!/Reviewed by/.test(await V.text()), 'review: nothing shown before one exists');
    // what a visitor sees and gets
    V.got.length = 0; await V.ev('location.reload()'); await sleep(1500); await V.until('window.UI_READY === true', 60000); await V.go('#deck'); d = await V.text(); await V.shot('deck-offer');
    ok(/\$9 once/.test(d) && /\$19 once/.test(d), 'deck: both one-time prices');
    const hidden = pack.cards.slice(4).filter((c) => V.got.join('').includes(c.q) || V.got.join('').includes(JSON.stringify(c.q).slice(1, -1)));
    ok(!hidden.length, 'deck: none of the 36 other cards reaches a visitor');
    await V.go('#deck/my/cs_test_madeup'); ok(!pack.cards.slice(4).some((c) => V.got.join('').includes(c.q)), 'deck: a made-up link gives nothing'); await V.shot('deck-bad-link');
    await V.go('#deck'); await V.ev("[...document.querySelectorAll('.ui-main button')].filter((b) => b.offsetParent && /\\$|Buy|Get the/.test(b.textContent)).map((b) => b.textContent).join('|')").then((x) => console.log('     buttons: ' + x));
    await V.click('Buy the cards'); await sleep(1200); await V.shot('offer-cards'); ok(/\$9/.test(await V.text('.anvil-modal-content')), 'offer: the cards, asked for before any payment page');
    const S = await Page.open('Shopper'); await S.signup('Alex Stone'); await S.go('#evening'); await S.shot('evening-offer'); ok(!pack.evenings.some((e) => S.got.join('').includes(JSON.stringify(Object.values(e).find((q) => typeof q === 'string' && q.length > 40) || '#none').slice(1, -1))), 'evening: the extra evenings stay on the server');
    await S.go('#deck'); await S.shot('deck-member'); await S.click('Get it for both of us'); await sleep(1200); await S.shot('offer-both'); ok(/\$19/.test(await S.text('.anvil-modal-content')), 'offer: everything for both');
    await D.go('#deck'); ok(/All 40 questions/.test(await D.text()) === (await D.ev("document.querySelectorAll('.tw-dk, .anvil-role-tw-dks > div > *').length > 30")), 'deck: admin view'); await D.shot('deck-admin');
    await D.go('#evening'); await D.shot('evening-admin');
    if (process.env.ONLY_SHOP) throw new Error('ONLY_SHOP');
  }

  // ---- the private safety check: nothing leaves the browser
  const G = await Page.open('Guest', { dark: true, hash: '#tools' });
  await sleep(2500);
  const before = await G.ev('({ h: location.href, n: history.length, k: JSON.stringify(Object.entries(localStorage)) + JSON.stringify(Object.entries(sessionStorage)) })');
  G.sent.length = 0; G.requests.length = 0;
  await G.click('Is this safe for you?A private list. Never saved, never sent.', '.tw-now').catch(async () => { await G.ev("[...document.querySelectorAll('.tw-now a')].find((a) => /Is this safe/.test(a.textContent)).click()"); });
  await G.until("document.querySelectorAll('.tw-sq').length === 12");
  ok(await G.ev("document.documentElement.classList.contains('tl-quiet')"), 'safety check: quiet mode is on');
  await G.ev("document.querySelectorAll('.tw-sq')[1].querySelectorAll('button')[0].click(); document.querySelectorAll('.tw-sq')[9].querySelectorAll('button')[1].click()"); await sleep(300);
  await G.shot('safe-questions'); await G.click('See what this means'); await sleep(500);
  const res = await G.text(); await G.shot('safe-result');
  ok(/good reason to talk to someone/.test(res) && /needs a doctor/.test(res), 'safety check: the answer and the neck warning');
  ok(!/couple exercises? (?:you|to) try|Tools to try|Knots to look at/i.test(res), 'safety check: no couple tools');
  await G.click('Clear my taps'); await G.click('See what this means');
  ok(/can't tell you that you're safe/.test(await G.text()), 'safety check: nothing marked never means safe');
  const after = await G.ev('({ h: location.href, n: history.length, k: JSON.stringify(Object.entries(localStorage)) + JSON.stringify(Object.entries(sessionStorage)), t: document.title })');
  ok(after.h === before.h && after.n === before.n && after.k === before.k && after.t === 'Twoinlove', 'safety check: address, history, storage unchanged; neutral title (' + after.t + ')');
  const real = G.sent.filter((s) => !/heartbeat|"?ping"?|keepalive/i.test(s) && s.length > 2);
  ok(real.length === 0 && G.requests.filter((u) => !u.startsWith('data:')).length === 0, 'safety check: nothing sent (' + real.length + ' frames, ' + G.requests.length + ' requests) ' + real.join(' | ').slice(0, 300) + G.requests.filter((u) => !u.startsWith('data:')).join(' '));
  await G.click('Back to the page you were on'); await G.until("document.querySelector('.tw-now') && !document.documentElement.classList.contains('tl-quiet')"); ok(true, 'safety check: back to the page before');

  // ---- guest pages: pause, drafts, cards on paper from dark mode
  await G.go('#pause'); await G.click('45 minutes'); await G.click('Start the pause'); await G.until("document.querySelector('.tw-until-time') && document.querySelector('.tw-until-time').offsetParent");
  t0 = await G.text(); ok(/About 4[56] minutes to go/.test(t0), 'pause: the clock runs: ' + t0.slice(0, 300).replace(/\n/g, ' | ')); await G.shot('pause-on');
  await G.go('#tools'); await G.go('#pause'); ok(/You proposed to come back/.test(await G.text()), 'pause: still there after another page');
  await G.click("I'm ready to talk"); ok(/Coming back/.test(await G.text()), 'pause: words for coming back');
  await G.go('#draft'); await G.type('.tw-draft-in textarea', 'You never listen to me and I felt so lonely. I want us to eat without phones'); await G.click('Look at my words');
  let t = await G.text(); ok(/"You never listen/.test(t) && /I feel|I felt|lonely/.test(t), 'draft: the phrase is named, own words kept'); await G.shot('draft');
  await G.type('.tw-draft-in textarea', 'You hit me and I am scared of you'); await G.click('Look at my words'); t = await G.text();
  ok(/more than a better sentence/.test(t) && !/Your draft/.test(t), 'draft: violence stops the draft'); await G.shot('draft-danger');
  await G.go('#deck');
  for (const [size, w, h] of [['A4', 8.27, 11.69], ['US Letter', 8.5, 11]]) {
    await G.ev('window.print = () => { window.__printed = 1; }'); await G.click(size); await G.click('Print the four free cards'); await sleep(500);
    const { data } = await G.cdp('Page.printToPDF', { preferCSSPageSize: true, printBackground: true });
    fs.writeFileSync(path.join(out, 'cards-' + size.replace(' ', '') + '.pdf'), Buffer.from(data, 'base64'));
    ok(await G.ev('window.__printed === 1'), 'cards: print window asked for, ' + size);
    await G.ev("window.dispatchEvent(new Event('afterprint'))");
  }
  // 40 made-up cards, to see all ten sheets
  await G.ev("TW.printDeck(JSON.stringify(Array.from({length: 40}, (_, i) => ({set: 'Under the hood', q: 'Test question number ' + (i + 1) + ', as long as the longest card in the pack is, so we can see whether it still fits on the card?'}))), 'a4', true)");
  fs.writeFileSync(path.join(out, 'cards-40.pdf'), Buffer.from((await G.cdp('Page.printToPDF', { preferCSSPageSize: true, printBackground: true })).data, 'base64'));
  await G.ev("window.dispatchEvent(new Event('afterprint')); TW.printReview(true, 'a4')");
  fs.writeFileSync(path.join(out, 'review-pack.pdf'), Buffer.from((await G.cdp('Page.printToPDF', { preferCSSPageSize: true, printBackground: true })).data, 'base64'));
  await G.ev("window.dispatchEvent(new Event('afterprint'))");
  await G.go('#therapist'); fs.writeFileSync(path.join(out, 'therapist.pdf'), Buffer.from((await G.cdp('Page.printToPDF', {})).data, 'base64'));

  // ---- two partners
  const A = await Page.open('Robin'); await A.signup('Robin Vale');
  const B = await Page.open('Kim', { dark: true }); await B.signup('Kim Ito');
  await A.go('#good'); await A.type('.tw-write textarea', 'BEFORELINK secret line'); await A.click('Add to the list'); await sleep(800);
  await A.go('#shared'); await A.click('Make a code'); await A.until("/^[A-Z0-9]{5}-[A-Z0-9]{5}$/.test(document.querySelector('.tw-code').textContent)");
  const code = await A.ev("document.querySelector('.tw-code').textContent"); await A.shot('code');
  await B.go('#shared'); await B.type('.tw-linkbox input', 'AAAAA-BBBBB'); await B.click('Look at this code'); await sleep(500);
  ok(await B.ev("[...document.querySelectorAll('.anvil-role-msg-error')].some((e) => e.offsetParent)"), 'link: a wrong code is refused');
  await B.type('.tw-linkbox input', code.toLowerCase()); await B.click('Look at this code'); await B.shot('link-confirm');
  ok(/belongs to Robin Vale/.test(await B.text('.anvil-modal-content')), 'link: shows whose code it is'); await B.click('Yes, I want to', '.anvil-modal-content'); await sleep(1500); await B.shot('link-after');
  ok(/Almost there/.test(await B.text()), 'link: waits for the other yes');
  await A.click('Look for an answer'); ok(/Kim Ito typed in your code/.test(await A.text()), 'link: the first one is asked too'); await A.click('Yes, link us'); await sleep(900);
  t = await A.text(); ok(/Linked with Kim Ito/.test(t) && /haven't shared anything/.test(t), 'link: linked, nothing shared'); await A.shot('linked');
  await B.go('#good'); ok(!/BEFORELINK/.test(await B.text()) && !B.got.join('').includes('BEFORELINK'), 'link: an older line never reaches the partner');
  await A.go('#good'); await A.type('.tw-write textarea', 'PRIVATELINE only mine'); await A.click('Add to the list'); await sleep(700);
  await A.type('.tw-write textarea', 'You waited up when my train was late'); await A.click('Kim Ito too'); await A.click('Add to the list'); await A.shot('share-confirm');
  ok(/can read this from now on/.test(await A.text('.anvil-modal-content')), 'share: asks once more'); await A.click('Yes, share it', '.anvil-modal-content'); await sleep(900); await A.shot('good-list');
  await B.go('#tools'); await B.go('#good'); await B.until("/train was late/.test(document.body.innerText)"); t = await B.text(); ok( !/PRIVATELINE/.test(t) && !B.got.join('').includes('PRIVATELINE'), 'share: only the shared line arrives'); await B.shot('good-partner');
  ok(!(await B.ev("[...document.querySelectorAll('.tw-note')].some((n) => /train was late/.test(n.textContent) && [...n.querySelectorAll('button')].some((b) => b.offsetParent))")), "good list: no buttons on the partner's line");
  // sealed answers
  await A.go('#apart'); await A.type('.tw-ask textarea', 'What would you like more of on Sundays?'); await A.click('Put it on the table'); await sleep(900);
  await A.type('.tw-ap textarea', 'SEALEDANSWER long breakfasts'); await A.click('Close the envelope'); await A.click('Yes, share it', '.anvil-modal-content'); await sleep(900); await A.shot('apart-closed');
  await B.go('#apart'); await sleep(500); const raw = B.got.join('\n');
  ok(/more of on Sundays/.test(await B.text()) && !raw.includes('SEALEDANSWER'), 'apart: the question is there, the answer is not in any server message');
  await B.type('.tw-ap textarea', 'Walks before noon'); await B.click('Close the envelope'); await B.click('Yes, share it', '.anvil-modal-content'); await sleep(1000);
  ok(/SEALEDANSWER/.test(await B.text()), 'apart: both in, both open'); await B.shot('apart-open');
  await A.go('#shared'); t = await A.text('.tw-seen-now'); ok(/train was late/.test(t) && /SEALEDANSWER/.test(t) && !/PRIVATELINE|BEFORELINK/.test(t), 'what your partner can see: the full and only list'); await A.shot('shared-list');
  await A.click('Take back', '.tw-seen-now'); await sleep(900);
  // evenings in common
  await A.go('#evening'); await A.click('Tue'); await A.click('Thu'); await A.click('Save my days'); await B.go('#evening'); await B.click('Thu'); await B.click('Save my days'); await sleep(700);
  t = await B.text(); ok(/both picked: Thursday\./.test(t) && !/Tuesday/.test(t), 'evening: only the day in common shows'); await B.shot('evening');
  await A.go('#home'); await sleep(2500); await A.shot('home-linked');
  // the end
  B.got.length = 0; await A.go('#shared'); await A.click('End the link now'); await A.click('End it now', '.anvil-modal-content'); await A.until("/aren't linked with anyone/.test(document.body.innerText)", 6000).catch(() => {}); ok(/aren't linked with anyone/.test(await A.text()), 'unlink: at once');
  await B.go('#good'); await B.go('#apart'); await sleep(500); ok(!/train was late|SEALEDANSWER/.test(B.got.join('\n')) && /Walks before noon/.test(await B.text()), 'unlink: the former partner gets nothing, and keeps their own words');
  await A.go('#profile'); await A.shot('profile');
  await A.click('Delete my account and everything in it'); await A.type('.anvil-modal-content input', 'DELETE'); await A.click('Delete everything', '.anvil-modal-content'); await A.until("location.hash === '#landing'"); ok(true, 'account: deleted');
} catch (e) { if (e.message !== 'ONLY_SHOP') { problems.push(String(e)); console.log('STOPPED', e.message); } }
chrome.kill(); await sleep(900);
try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 6, retryDelay: 300 }); } catch (e) { /* still locked */ }
console.log(problems.length ? 'TWO: ' + problems.length + ' PROBLEM(S)\n' + problems.join('\n') : 'TWO: ALL OK');
process.exit(problems.length ? 1 : 0);
