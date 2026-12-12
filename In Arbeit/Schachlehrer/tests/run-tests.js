/* Tests: node tests/run-tests.js */
'use strict';
const { loadLogic, loadBackground } = require('./harness');

let fails = 0, passes = 0;
function ok(cond, name, info) {
  if (cond) passes++;
  else {
    fails++;
    console.log('FEHLER:', name, info !== undefined ? JSON.stringify(info) : '');
  }
}

const L = loadLogic();
const { SLAreas, SLChess, SLExplain, SLClassify } = L;

// ---------- Bereiche ----------
const S = SLAreas.mergeSettings(null);
const allowed = ['/play/computer', '/play/computer/discover', '/analysis', '/analysis/game/live/12345', '/puzzles/learning', '/daily', '/lessons/x', '/drills', '/practice'];
const blocked = ['/game/live/123', '/game/daily/55', '/live', '/play/online', '/play/online/new', '/play/arena', '/puzzles/rated', '/puzzles/rush', '/puzzles/battle', '/puzzles', '/tournament/live/x', '/variants', '/', '/home', '/play/computerx'];
allowed.forEach((p) => ok(SLAreas.check(p, S).allowed, 'erlaubt ' + p));
blocked.forEach((p) => ok(!SLAreas.check(p, S).allowed, 'gesperrt ' + p));
ok(SLAreas.check('/game/live/1', S).reason === 'blocked', 'Live-Partie = harte Sperre');
const off = SLAreas.mergeSettings({ areas: { bots: false } });
ok(!SLAreas.check('/play/computer', off).allowed && SLAreas.check('/play/computer', off).reason === 'disabled', 'Bereich abschaltbar');
ok(SLAreas.check('/analysis', off).allowed, 'andere Bereiche bleiben an');
ok(!SLAreas.checkUrl('https://evil.com/play/computer', S).allowed, 'fremde Domain');
ok(SLAreas.checkUrl('https://www.chess.com/play/computer', S).allowed, 'www.chess.com');
// Auch wenn jemand im Speicher ein "live"-Feld setzt: keine Wirkung
ok(!SLAreas.check('/game/live/1', SLAreas.mergeSettings({ areas: { live: true, game: true } })).allowed, 'Live nicht freischaltbar');

// ---------- Erklärungen ----------
function ex(fen, uci, score, pv) {
  return SLExplain.explain(fen, { move: uci, pv: pv || [uci], score: score || { cp: 0 } });
}
// Springergabel: weißer Springer e5 -> c6? Nimm klassische Gabel Sc7+
let r = ex('r3k3/8/8/1N6/8/8/8/4K3 w - - 0 1', 'b5c7', { cp: 500 });
ok(r.reasons.some((x) => /Gabel/.test(x)), 'Gabel erkannt', r.reasons);
ok(r.reasons.some((x) => /Schach/.test(x)), 'Schach erkannt', r.reasons);
r = ex('4k3/8/8/7r/8/8/8/3QK3 w - - 0 1', 'd1h5', { cp: 900 }); // ungedeckter Turm h5
ok(r.reasons.some((x) => /ungedeckten Turm/.test(x)), 'gratis Material', r.reasons);
r = ex('6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1', 'a1a8', { mate: 1 });
ok(r.reasons.some((x) => /Schachmatt/.test(x)), 'Matt erkannt', r.reasons);
r = ex('r1bqkbnr/pppppppp/2n5/8/8/5N2/PPPPPPPP/RNBQKB1R w KQkq - 2 2', 'e2e4', { cp: 40 });
ok(r.reasons.some((x) => /Zentrum/.test(x)), 'Zentrum', r.reasons);
ok(r.san === 'e4', 'SAN', r.san);
r = ex('rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1', 'g1f3', { cp: 20 }, ['g1f3', 'd7d5', 'd2d4']);
ok(r.reasons.some((x) => /Entwickelt/.test(x)), 'Entwicklung', r.reasons);
ok(r.line === '1. Sf3 d5 2. d4', 'Folge mit Zugnummern (deutsche Notation)', r.line);
r = ex('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1', 'e1g1', { cp: 0 });
ok(r.reasons.some((x) => /Rochade/.test(x)), 'Rochade', r.reasons);
// Figur retten: weißer Läufer c4 von Bauer b5 angegriffen
r = ex('4k3/8/8/1p6/2B5/8/8/4K3 w - - 0 1', 'c4d3', { cp: 200 });
ok(r.reasons.some((x) => /Rettet/.test(x)), 'Figur retten', r.reasons);
ok(SLExplain.evalText({ cp: 125 }) === '+1,25' && SLExplain.evalText({ cp: -40 }) === '−0,40' && SLExplain.evalText({ mate: -3 }) === '−M3', 'Bewertungstext');

// ---------- Bewertung ----------
const W = (cp) => ({ cp });
const before = { lines: [{ move: 'e2e4', score: W(30) }, { move: 'd2d4', score: W(25) }] };
const F0 = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
ok(SLClassify.classify(F0, 'e2e4', before, W(30)).cat === 'best', 'bester Zug');
ok(SLClassify.classify(F0, 'd2d4', before, W(15)).cat === 'excellent', 'exzellent');
ok(SLClassify.classify(F0, 'g2g4', before, W(-120)).cat === 'mistake' || SLClassify.classify(F0, 'g2g4', before, W(-120)).cat === 'blunder', 'Fehler', SLClassify.classify(F0, 'g2g4', before, W(-120)));
ok(SLClassify.classify(F0, 'f2f3', before, W(-500)).cat === 'blunder', 'Patzer');
ok(SLClassify.classify(F0, 'a2a3', before, W(-10)).cat === 'good' || SLClassify.classify(F0, 'a2a3', before, W(-10)).cat === 'inaccuracy', 'gut/ungenau', SLClassify.classify(F0, 'a2a3', before, W(-10)));
// Schwarz am Zug: Vorzeichen
const Fb = 'rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1';
const bb = { lines: [{ move: 'e7e5', score: W(-20) }, { move: 'c7c5', score: W(-25) }] };
ok(SLClassify.classify(Fb, 'e7e5', bb, W(-20)).cat === 'best', 'Schwarz bester');
ok(SLClassify.classify(Fb, 'g7g5', bb, W(300)).cat === 'blunder', 'Schwarz Patzer');
// Einziger Zug -> sehr gut
const only = { lines: [{ move: 'e2e4', score: W(200) }, { move: 'd2d4', score: W(-150) }] };
ok(SLClassify.classify(F0, 'e2e4', only, W(200)).cat === 'great', 'sehr gut');
// Verpasst: Gewinn ausgelassen
const win = { lines: [{ move: 'e2e4', score: W(600) }, { move: 'd2d4', score: W(100) }] };
ok(SLClassify.classify(F0, 'd2d4', win, W(30)).cat === 'miss', 'verpasst');
// Opfer: Läufer auf h7 (geschlagen vom König) -> brillant, wenn Engine es mag
const sacFen = 'r1bq1rk1/pppn1ppp/4p3/3pP3/1b1P4/2NB1N2/PPP2PPP/R2QK2R w KQ - 0 8';
ok(SLClassify.isSacrifice(sacFen, 'd3h7'), 'Opfer erkannt');
ok(!SLClassify.isSacrifice('4k3/8/8/8/8/8/3q4/3RK3 w - - 0 1', 'd1d2'), 'normales Schlagen ist kein Opfer');
ok(!SLClassify.isSacrifice('3k4/8/3P4/8/8/8/8/4R1K1 w - - 0 1', 'e1e7'), 'gedeckter Turm, nur König greift an: kein Opfer');
ok(SLClassify.classify(sacFen, 'd3h7', { lines: [{ move: 'd3h7', score: W(150) }, { move: 'e1g1', score: W(100) }] }, W(150)).cat === 'brilliant', 'brillant');
// Matt gesetzt -> bester Zug
ok(SLClassify.classify('6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1', 'a1a8', { lines: [{ move: 'a1a8', score: { mate: 1 } }] }, null, 'mate').cat === 'best', 'Matt = bester Zug');

// ---------- Hintergrund + echte Engine ----------
(async () => {
  let url = 'https://www.chess.com/play/computer';
  const bg = loadBackground({ tabUrl: () => url });
  const t0 = Date.now();
  const res = await bg.send({ type: 'analyze', fen: F0, multipv: 3 });
  ok(res.lines.length === 3, 'MultiPV 3 Linien', res.lines.length);
  ok(res.depth >= 8, 'Tiefe', res.depth);
  ok(res.lines.every((l) => /^[a-h][1-8][a-h][1-8]/.test(l.move) && l.pv.length), 'Züge im UCI-Format');
  console.log('  Engine Startstellung:', res.lines.map((l) => l.move + ' ' + l.cp).join(' | '), 'Tiefe', res.depth, (Date.now() - t0) + 'ms');
  // Matt in 1 finden
  const m = await bg.send({ type: 'analyze', fen: '6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1', multipv: 1 });
  ok(m.lines[0].move === 'a1a8' && m.lines[0].mate === 1, 'Matt in 1', m.lines[0]);
  // Seitenwechsel auf Live-Partie -> Engine verweigert
  url = 'https://www.chess.com/game/live/123';
  let refused = false;
  try {
    await bg.send({ type: 'analyze', fen: F0, multipv: 1 });
  } catch (e) {
    refused = /gesperrt/.test(e.message);
  }
  ok(refused, 'Engine verweigert in Live-Partie');
  url = 'https://www.chess.com/play/computer';
  bg.store.sl_settings = { areas: { bots: false } };
  refused = false;
  try {
    await bg.send({ type: 'analyze', fen: F0, multipv: 1 });
  } catch (e) {
    refused = true;
  }
  ok(refused, 'Engine verweigert in abgeschaltetem Bereich');
  let bad = false;
  try {
    await bg.send({ type: 'analyze', fen: 'quatsch', multipv: 1 });
  } catch (e) {
    bad = true;
  }
  ok(bad, 'ungültige FEN abgelehnt');

  console.log(`\n${passes} ok, ${fails} Fehler`);
  process.exit(fails ? 1 : 0);
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
