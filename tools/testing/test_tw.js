/* node tools/testing/test_tw.js : the browser-only rules of tw-kit.js (repair drafts, calendar file, print sheets). */
const fs = require('fs'), path = require('path'), assert = require('assert');
global.window = {}; global.document = {};
const kit = path.join(__dirname, '../../theme/assets/tw-kit.js');
require(kit);
const T = window.TW;
const danger = ['you hit me last night', 'he pushes me', 'I am scared of you', 'I\u2019m afraid of him', 'she won\u2019t let me see my friends', 'He put his hands around my neck',
  'I slapped you, I am sorry', 'you threatened to take the kids', 'you said you would kill me', 'you forced me to have sex', 'you go through my phone', 'I am afraid to come home',
  'you locked me out', 'You track me', 'do it or else', 'I want to hurt myself', 'I grabbed your arm'];
const fine = ['you hurt me when you forgot my birthday', 'I am afraid of losing you', 'you push me away', 'I am scared of you leaving', 'my back is killing me', 'you threatened to break up',
  'You always leave the dishes', 'You are on your phone all evening', 'I felt hit by the news', 'you never let me finish a sentence', 'I was afraid you would be late'];
danger.forEach((x) => assert(T.draft.danger(x), 'should stop: ' + x));
fine.forEach((x) => assert(!T.draft.danger(x), 'should not stop: ' + x));
danger.forEach((x) => assert.strictEqual(JSON.parse(T.draft.look(x)).notes.length, 0, 'no advice on danger: ' + x));
const d = JSON.parse(T.draft.look('You never listen. I felt lonely. I\u2019m sorry I shouted, but you started it. I want us to talk.'));
assert.deepStrictEqual(d.notes.map((n) => n.kind), ['always', 'but']);
assert.strictEqual(d.feel, 'lonely'); assert.strictEqual(d.part, 'I\'m sorry I shouted'); assert.strictEqual(d.ask, 'I want us to talk');
assert.strictEqual(T.draft.build(JSON.stringify({ moment: 'You left early', feel: 'alone', part: '', ask: '' })), 'When you left early, I felt alone.');
assert.strictEqual(T.draft.build('{}'), '');
const ics = T.icsText({ days: ['TU', 'FR'], time: '20:30', title: 'Ten minutes' }, '2026-12-26T12:00:00');
assert(/DTSTART:20261229T203000\r\n/.test(ics) && /BYDAY=TU,FR/.test(ics) && !/love|partner|couple/i.test(ics), 'calendar file: next day, neutral words');
const cards = Array.from({ length: 40 }, (_, i) => ({ set: 'S', q: '<b>' + i }));
const html = T.deckHtml(cards, 'a4');
assert.strictEqual(html.split('<section').length - 1, 10); assert.strictEqual(html.split('tw-piece"').length - 1, 40); assert(!html.includes('<b>0'), 'escaped');
// nothing in this file may talk to a server
assert(!/fetch\(|XMLHttp|WebSocket|sendBeacon|localStorage/.test(fs.readFileSync(kit, 'utf8')), 'tw-kit.js stays offline');
console.log('tw-kit: ALL OK');
