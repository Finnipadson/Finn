/* Schachlehrer – Content-Script auf chess.com.
 * Liest die Stellung vom chess.com-Brett, zeigt Top-3-Züge (Pfeile + Panel),
 * Erklärungen und im Live-Modus Zugbewertungen in der Zugliste.
 * Läuft NUR in erlaubten Bereichen (SLAreas); die Engine im Hintergrund prüft zusätzlich.
 */
(function () {
  'use strict';
  if (globalThis.__schachlehrer) return;
  globalThis.__schachlehrer = true;

  const START_FEN = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
  const ARROW_COLORS = ['#3fb950', '#4c8eda', '#e3b341'];
  const CATS = SLClassify.CATS;
  const E = SLExplain;

  let settings = SLAreas.mergeSettings(null);
  let active = false; // erlaubter Bereich + Brett vorhanden
  let lastPath = '';
  let lastFen = '';
  let lastHistKey = '';
  const prevOf = new Map(); // fenAfter -> fenBefore (selbst beobachtet)

  // Engine-Cache
  const cache = new Map(); // fen -> {multipv, res}
  const inflight = new Map();

  // Hinweise
  let hints = null; // {fen, lines:[...], open:Set}
  let hintToken = 0;

  // Live-Bewertung
  const ratings = new Map(); // key "i:fenAfter" -> {i, san, uci, color, cls, before, fenBefore, fenAfter}
  const pendingRate = new Set();
  let rateBusy = false;
  let liveOpen = false; // "Warum?" beim besseren Zug offen
  let autoTopFen = '';

  // ---------- Einstellungen ----------
  browser.storage.local.get('sl_settings').then((r) => {
    settings = SLAreas.mergeSettings(r.sl_settings);
    renderPanel();
  });
  browser.storage.onChanged.addListener((ch, area) => {
    if (area !== 'local' || !ch.sl_settings) return;
    const oldMode = settings.mode;
    const oldTime = settings.movetime;
    settings = SLAreas.mergeSettings(ch.sl_settings.newValue);
    if (oldTime !== settings.movetime) cache.clear();
    if (oldMode !== settings.mode) {
      clearHints();
      autoTopFen = '';
    }
    lastPath = ''; // Bereich neu prüfen
    tick();
    renderPanel();
  });
  function saveSettings(patch) {
    settings = SLAreas.mergeSettings(Object.assign({}, settings, patch));
    browser.storage.local.set({ sl_settings: settings });
  }

  // ---------- chess.com-Brett lesen ----------
  function getBoard() {
    return document.querySelector('wc-chess-board');
  }
  function getGame(board) {
    try {
      const raw = board.wrappedJSObject || board; // Firefox: Seitenobjekte über wrappedJSObject
      return raw.game || null;
    } catch (e) {
      return null;
    }
  }
  function toArray(a) {
    const out = [];
    if (!a) return out;
    for (let i = 0; i < a.length; i++) out.push(String(a[i]));
    return out;
  }

  function readState(board) {
    const game = getGame(board);
    const st = { fen: null, history: [], mover: null, rateBoth: true, flipped: false, startFen: null };
    st.flipped = board.classList.contains('flipped');
    if (game) {
      try {
        st.fen = String(game.getFEN());
      } catch (e) {}
      try {
        st.history = toArray(game.getHistoryFENs());
      } catch (e) {}
      try {
        const mode = game.getMode();
        const usePA = !!(mode && mode.usePlayingAs);
        const pa = game.getPlayingAs();
        if (usePA && (pa === 1 || pa === 2)) {
          st.mover = pa === 1 ? 'w' : 'b';
          st.rateBoth = false;
        }
      } catch (e) {}
      try {
        const h = game.getHeaders();
        if (h && h.FEN) st.startFen = String(h.FEN);
      } catch (e) {}
      try {
        const o = game.getOptions();
        if (o && typeof o.flipped === 'boolean') st.flipped = o.flipped;
      } catch (e) {}
    }
    if (!st.fen) st.fen = fenFromDom(board);
    return st;
  }

  // Notlösung, falls chess.com die Spiel-API ändert: Stellung aus den Figuren-Divs
  function fenFromDom(board) {
    const grid = Array.from({ length: 8 }, () => Array(8).fill(null));
    let n = 0;
    board.querySelectorAll('.piece').forEach((el) => {
      const cls = el.className;
      const pm = / ([wb])([pnbrqk])( |$)/.exec(' ' + cls + ' ');
      const sm = /square-(\d)(\d)/.exec(cls);
      if (!pm || !sm) return;
      const f = +sm[1] - 1, r = +sm[2] - 1;
      if (f < 0 || f > 7 || r < 0 || r > 7) return;
      grid[7 - r][f] = pm[1] === 'w' ? pm[2].toUpperCase() : pm[2];
      n++;
    });
    if (!n) return null;
    const rows = grid.map((row) => {
      let s = '', e = 0;
      for (const c of row) {
        if (!c) e++;
        else {
          if (e) s += e;
          e = 0;
          s += c;
        }
      }
      return s + (e || '');
    });
    // Wer ist am Zug? Figur auf einem markierten "letzter Zug"-Feld hat gerade gezogen.
    let turn = 'w';
    board.querySelectorAll('.highlight').forEach((h) => {
      const sm = /square-(\d)(\d)/.exec(h.className);
      if (!sm) return;
      const c = grid[8 - +sm[2]][+sm[1] - 1];
      if (c) turn = c === c.toUpperCase() ? 'b' : 'w';
    });
    const g = (sq) => grid[8 - +sq[1]]['abcdefgh'.indexOf(sq[0])];
    let cast = '';
    if (g('e1') === 'K') {
      if (g('h1') === 'R') cast += 'K';
      if (g('a1') === 'R') cast += 'Q';
    }
    if (g('e8') === 'k') {
      if (g('h8') === 'r') cast += 'k';
      if (g('a8') === 'r') cast += 'q';
    }
    return rows.join('/') + ' ' + turn + ' ' + (cast || '-') + ' - 0 1';
  }

  function samePos(a, b) {
    if (!a || !b) return false;
    const x = a.split(' '), y = b.split(' ');
    return x[0] === y[0] && x[1] === y[1];
  }

  /** Welcher Zug führt von fenBefore nach fenAfter? */
  function findMove(fenBefore, fenAfter) {
    try {
      const c = new SLChess();
      if (!c.load(fenBefore)) return null;
      for (const m of c.moves({ verbose: true })) {
        c.move(m);
        if (samePos(c.fen(), fenAfter)) {
          c.undo();
          return { uci: m.from + m.to + (m.promotion || ''), san: E.de(m.san), color: m.color };
        }
        c.undo();
      }
    } catch (e) {}
    return null;
  }

  // ---------- Engine ----------
  function toWhite(fen, l) {
    const white = fen.split(' ')[1] === 'w';
    const s = white ? 1 : -1;
    return {
      move: l.move,
      pv: l.pv,
      depth: l.depth,
      score: l.mate != null ? { mate: l.mate * s } : { cp: (l.cp || 0) * s },
    };
  }

  function analyze(fen, multipv, priority) {
    const c = cache.get(fen);
    if (c && c.multipv >= multipv) return Promise.resolve(c.res);
    const key = fen + '|' + multipv;
    if (inflight.has(key)) return inflight.get(key);
    const p = browser.runtime
      .sendMessage({ type: 'analyze', fen, multipv, priority })
      .then((r) => {
        const res = { fen, depth: r.depth, lines: r.lines.map((l) => toWhite(fen, l)) };
        const old = cache.get(fen);
        if (!old || old.multipv <= multipv) cache.set(fen, { multipv, res });
        if (cache.size > 400) cache.delete(cache.keys().next().value);
        return res;
      })
      .finally(() => inflight.delete(key));
    inflight.set(key, p);
    return p;
  }

  function terminal(fen) {
    try {
      const c = new SLChess();
      if (!c.load(fen)) return null;
      if (c.in_checkmate()) return 'mate';
      if (c.in_stalemate() || c.insufficient_material()) return 'draw';
      if (!c.moves().length) return 'draw';
    } catch (e) {}
    return null;
  }

  // ---------- UI-Grundgerüst (Shadow DOM, damit chess.com-CSS nicht stört) ----------
  const host = document.createElement('div');
  host.id = 'schachlehrer-host';
  host.style.cssText = 'all:initial;position:fixed;inset:0;pointer-events:none;z-index:2147483000;';
  const root = host.attachShadow({ mode: 'open' });
  root.innerHTML = `
  <style>
    :host{all:initial}
    *{box-sizing:border-box;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
    svg.ov{position:fixed;pointer-events:none;overflow:visible}
    .panel{position:fixed;right:18px;bottom:18px;width:310px;max-height:70vh;display:flex;flex-direction:column;
      background:#1f1e1b;color:#e8e6e1;border:1px solid #3a3833;border-radius:12px;
      box-shadow:0 10px 30px rgba(0,0,0,.45);pointer-events:auto;font-size:13px;line-height:1.35;overflow:hidden}
    .head{display:flex;align-items:center;gap:8px;padding:9px 10px;background:#2a2925;cursor:move;user-select:none}
    .head .t{font-weight:700;flex:1;font-size:13.5px;letter-spacing:.2px}
    .head .t span{color:#7fb341}
    .iconbtn{background:none;border:0;color:#aaa;cursor:pointer;font-size:15px;padding:2px 6px;border-radius:6px}
    .iconbtn:hover{background:#3a3833;color:#fff}
    .tabs{display:flex;gap:4px;padding:8px 10px 0}
    .tab{flex:1;padding:6px 4px;border-radius:8px;border:1px solid #3a3833;background:#262521;color:#bbb;cursor:pointer;font-size:12px;font-weight:600}
    .tab.on{background:#7fb341;border-color:#7fb341;color:#14210a}
    .body{padding:10px;overflow:auto}
    .btn{width:100%;padding:9px;border-radius:9px;border:0;background:#7fb341;color:#14210a;font-weight:700;font-size:13.5px;cursor:pointer}
    .btn:hover{background:#90c752}
    .btn.sec{background:#34332e;color:#e8e6e1}
    .btn.sec:hover{background:#403f39}
    .kbd{display:inline-block;border:1px solid #5a584f;border-bottom-width:2px;border-radius:4px;padding:0 5px;font-size:11px;margin-left:4px}
    .status{color:#9a978f;font-size:12px;margin-top:8px;min-height:16px}
    .row{border:1px solid #34332e;border-radius:9px;margin-top:8px;overflow:hidden}
    .row .top{display:flex;align-items:center;gap:8px;padding:7px 9px;background:#262521}
    .dot{width:20px;height:20px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:11px;color:#111;flex:none}
    .san{font-weight:700;font-size:14px;flex:1}
    .ev{font-variant-numeric:tabular-nums;color:#cfcac0;font-weight:600}
    .why{background:none;border:1px solid #4a4840;color:#cfcac0;border-radius:6px;font-size:11.5px;padding:2px 7px;cursor:pointer}
    .why:hover{border-color:#7fb341;color:#fff}
    .ex{padding:8px 10px;border-top:1px solid #34332e;background:#1b1a17}
    .ex ul{margin:0;padding-left:17px}
    .ex li{margin:2px 0}
    .ex .ln{margin-top:6px;color:#9a978f;font-size:12px}
    .ex .ew{color:#9a978f;font-size:12px;margin-bottom:4px}
    .badge{display:inline-flex;align-items:center;justify-content:center;min-width:22px;height:22px;padding:0 5px;border-radius:11px;color:#fff;font-weight:800;font-size:12px}
    .card{display:flex;gap:10px;align-items:center;padding:8px;border-radius:9px;background:#262521}
    .card .big{min-width:34px;height:34px;border-radius:17px;font-size:15px}
    .card .txt{flex:1}
    .card .txt b{font-size:14px}
    .muted{color:#9a978f;font-size:12px}
    .sum{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
    .sum .it{display:flex;align-items:center;gap:4px;font-size:12px;color:#cfcac0}
    .sum .badge{min-width:18px;height:18px;font-size:10.5px}
    .collapsed .tabs,.collapsed .body{display:none}
    .link{position:fixed;right:18px;bottom:18px;pointer-events:auto;background:#7fb341;color:#14210a;font-weight:700;
      padding:10px 14px;border-radius:10px;text-decoration:none;font-size:13px;box-shadow:0 6px 20px rgba(0,0,0,.4)}
    .hidden{display:none!important}
    .note{margin-top:8px;font-size:11.5px;color:#9a978f}
  </style>
  <svg class="ov hidden" viewBox="0 0 8 8"></svg>
  <div class="panel hidden">
    <div class="head"><div class="t">♞ <span>Schach</span>lehrer</div>
      <button class="iconbtn" data-act="collapse" title="Einklappen">–</button></div>
    <div class="tabs">
      <button class="tab" data-mode="hints">Hinweise</button>
      <button class="tab" data-mode="live">Live-Bewertung</button>
    </div>
    <div class="body"></div>
  </div>
  <a class="link hidden" target="_self">🔍 Partie mit Schachlehrer analysieren</a>`;
  const ov = root.querySelector('svg.ov');
  const panel = root.querySelector('.panel');
  const body = root.querySelector('.body');
  const link = root.querySelector('.link');
  let statusText = '';

  function mount() {
    if (!host.isConnected) (document.body || document.documentElement).appendChild(host);
  }

  // Panel verschieben
  (function drag() {
    const head = root.querySelector('.head');
    let sx, sy, ox, oy, on = false;
    head.addEventListener('mousedown', (e) => {
      if (e.target.closest('button')) return;
      on = true;
      const r = panel.getBoundingClientRect();
      sx = e.clientX; sy = e.clientY; ox = r.left; oy = r.top;
      e.preventDefault();
    });
    window.addEventListener('mousemove', (e) => {
      if (!on) return;
      const x = Math.max(0, Math.min(window.innerWidth - 80, ox + e.clientX - sx));
      const y = Math.max(0, Math.min(window.innerHeight - 40, oy + e.clientY - sy));
      Object.assign(panel.style, { left: x + 'px', top: y + 'px', right: 'auto', bottom: 'auto' });
    });
    window.addEventListener('mouseup', () => (on = false));
  })();

  root.addEventListener('click', (e) => {
    const t = e.target.closest('[data-act],[data-mode],[data-why]');
    if (!t) return;
    if (t.dataset.mode) {
      saveSettings({ mode: t.dataset.mode });
      return;
    }
    if (t.dataset.why != null) {
      if (t.dataset.why === 'live') liveOpen = !liveOpen;
      else if (hints) {
        const i = +t.dataset.why;
        hints.open.has(i) ? hints.open.delete(i) : hints.open.add(i);
      }
      renderPanel();
      return;
    }
    const act = t.dataset.act;
    if (act === 'collapse') saveSettings({ panelCollapsed: !settings.panelCollapsed });
    else if (act === 'hint') toggleHints();
  });

  function esc(s) {
    return String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
  }
  function badgeHtml(cat, extra) {
    const c = CATS[cat];
    return `<span class="badge ${extra || ''}" style="background:${c.color}" title="${c.label}">${c.sym}</span>`;
  }

  // ---------- Panel ----------
  function topListHtml(h) {
    if (!h) return '';
    if (!h.lines.length) return '<div class="status">Keine Züge möglich – die Partie ist vorbei.</div>';
    return h.lines
      .map((l, i) => {
        const others = h.lines.filter((_, j) => j !== i);
        const ex = h.ex[i] || (h.ex[i] = E.explain(h.fen, l, i === 0 ? others : null));
        const open = h.open.has(i);
        return `<div class="row"><div class="top">
          <span class="dot" style="background:${ARROW_COLORS[i]}">${i + 1}</span>
          <span class="san">${esc(ex.san)}</span><span class="ev">${esc(ex.eval)}</span>
          <button class="why" data-why="${i}">${open ? 'Zu' : 'Warum?'}</button></div>
          ${open ? `<div class="ex"><div class="ew">${esc(ex.evalWords)}</div><ul>${ex.reasons.map((r) => `<li>${esc(r)}</li>`).join('')}</ul>
          <div class="ln">Folge: ${esc(ex.line)}</div></div>` : ''}</div>`;
      })
      .join('');
  }

  function liveHtml() {
    const st = lastState;
    let html = '';
    const list = currentRatings(st);
    const last = list.length ? list[list.length - 1] : null;
    if (!last) {
      html += `<div class="muted">Mach einen Zug – er wird hier bewertet${st && !st.rateBoth && !settings.rateOpponent ? ' (nur deine Züge)' : ''}.</div>`;
    } else {
      const c = CATS[last.cls.cat];
      const moveNo = Math.floor(last.i / 2) + 1 + (st && st.startFen ? (+st.startFen.split(' ')[5] || 1) - 1 : 0);
      const label = moveNo + (last.color === 'w' ? '. ' : '... ') + last.san;
      html += `<div class="card">${badgeHtml(last.cls.cat, 'big')}<div class="txt"><b>${esc(label)}</b> – ${esc(c.label)}
        <div class="muted">${esc(lossWords(last.cls))}</div></div></div>`;
      const bestLine = last.before.lines[0];
      if (bestLine && bestLine.move !== last.uci && !['best', 'brilliant', 'great'].includes(last.cls.cat)) {
        const ex = last.bestEx || (last.bestEx = E.explain(last.fenBefore, bestLine, last.before.lines.slice(1)));
        html += `<div class="row"><div class="top"><span class="dot" style="background:${CATS.best.color}">★</span>
          <span class="san">Besser: ${esc(ex.san)}</span><span class="ev">${esc(ex.eval)}</span>
          <button class="why" data-why="live">${liveOpen ? 'Zu' : 'Warum?'}</button></div>
          ${liveOpen ? `<div class="ex"><ul>${ex.reasons.map((r) => `<li>${esc(r)}</li>`).join('')}</ul><div class="ln">Folge: ${esc(ex.line)}</div></div>` : ''}</div>`;
      } else if (bestLine) {
        const ex = last.myEx || (last.myEx = E.explain(last.fenBefore, bestLine, last.before.lines.slice(1)));
        html += `<div class="row"><div class="top"><span class="dot" style="background:${CATS[last.cls.cat].color}">${CATS[last.cls.cat].sym}</span>
          <span class="san">Warum ${esc(ex.san)} stark ist</span>
          <button class="why" data-why="live">${liveOpen ? 'Zu' : 'Warum?'}</button></div>
          ${liveOpen ? `<div class="ex"><ul>${ex.reasons.map((r) => `<li>${esc(r)}</li>`).join('')}</ul></div>` : ''}</div>`;
      }
      // Zusammenfassung
      const counts = {};
      list.forEach((r) => (counts[r.cls.cat] = (counts[r.cls.cat] || 0) + 1));
      html += '<div class="sum">' + SLClassify.ORDER.filter((k) => counts[k]).map((k) => `<span class="it">${badgeHtml(k)} ${counts[k]}× ${esc(CATS[k].label)}</span>`).join('') + '</div>';
    }
    if (pendingRate.size || rateBusy) html += `<div class="status">Bewerte Züge … (${pendingRate.size + (rateBusy ? 1 : 0)} offen)</div>`;
    if (settings.liveShowTop) html += '<div class="note">Top-Züge im Live-Modus: an</div>' + topListHtml(hints);
    return html;
  }

  function lossWords(cls) {
    const l = Math.round(cls.loss);
    if (cls.cat === 'brilliant') return 'Starkes Opfer – und es funktioniert!';
    if (cls.cat === 'great') return 'Der einzige wirklich gute Zug in dieser Stellung.';
    if (cls.cat === 'best') return 'Genau der Zug der Engine.';
    if (cls.cat === 'miss') return 'Du hattest eine Gewinnchance und hast sie verpasst (−' + l + ' % Gewinnchance).';
    return l <= 0 ? 'Praktisch so gut wie der beste Zug.' : 'Kostet etwa ' + l + ' % Gewinnchance.';
  }

  function renderPanel() {
    if (!active) {
      panel.classList.add('hidden');
      return;
    }
    panel.classList.remove('hidden');
    panel.classList.toggle('collapsed', !!settings.panelCollapsed);
    root.querySelector('[data-act="collapse"]').textContent = settings.panelCollapsed ? '+' : '–';
    root.querySelectorAll('.tab').forEach((t) => t.classList.toggle('on', t.dataset.mode === settings.mode));
    let html = '';
    if (settings.mode === 'hints') {
      html += `<button class="btn" data-act="hint">${hints ? 'Hinweise ausblenden' : 'Top 3 Züge zeigen'}<span class="kbd">H</span></button>`;
      html += topListHtml(hints);
    } else {
      html += liveHtml();
    }
    html += `<div class="status">${esc(statusText)}</div>`;
    body.innerHTML = html;
  }

  function setStatus(t) {
    statusText = t;
    renderPanel();
  }

  // ---------- Pfeile & Brett-Abzeichen ----------
  function sqXY(sq, flipped) {
    const f = 'abcdefgh'.indexOf(sq[0]), r = +sq[1] - 1;
    return flipped ? [7 - f, r] : [f, 7 - r];
  }

  function drawOverlay() {
    const board = getBoard();
    const st = lastState;
    if (!active || !board || !st) {
      ov.classList.add('hidden');
      return;
    }
    const rect = board.getBoundingClientRect();
    if (rect.width < 50) {
      ov.classList.add('hidden');
      return;
    }
    Object.assign(ov.style, { left: rect.left + 'px', top: rect.top + 'px', width: rect.width + 'px', height: rect.height + 'px' });
    let s = '';
    const showArrows = hints && samePos(hints.fen, st.fen) && (settings.mode === 'hints' || settings.liveShowTop);
    if (showArrows) {
      // in umgekehrter Reihenfolge zeichnen, damit Pfeil 1 oben liegt
      for (let i = hints.lines.length - 1; i >= 0; i--) {
        const u = hints.lines[i].move;
        s += arrowSvg(sqXY(u.slice(0, 2), st.flipped), sqXY(u.slice(2, 4), st.flipped), ARROW_COLORS[i], i + 1, i === 0);
      }
    }
    if (settings.mode === 'live') {
      const list = currentRatings(st);
      const last = list[list.length - 1];
      if (last && last.i === st.history.length - 1) {
        const [x, y] = sqXY(last.uci.slice(2, 4), st.flipped);
        const c = CATS[last.cls.cat];
        s += `<g><circle cx="${x + 0.84}" cy="${y + 0.16}" r="0.2" fill="${c.color}" stroke="#fff" stroke-width="0.035"/>
          <text x="${x + 0.84}" y="${y + 0.235}" text-anchor="middle" font-size="0.21" font-weight="800" fill="#fff" font-family="system-ui,sans-serif">${c.sym}</text></g>`;
      }
    }
    if (!s) {
      ov.classList.add('hidden');
      return;
    }
    ov.innerHTML = s;
    ov.classList.remove('hidden');
  }

  function arrowSvg(a, b, color, num, main) {
    const ax = a[0] + 0.5, ay = a[1] + 0.5, bx = b[0] + 0.5, by = b[1] + 0.5;
    const dx = bx - ax, dy = by - ay;
    const len = Math.hypot(dx, dy) || 1;
    const ux = dx / len, uy = dy / len;
    const w = main ? 0.2 : 0.15, head = 0.42, hw = main ? 0.46 : 0.38;
    const ex = bx - ux * 0.12, ey = by - uy * 0.12; // Spitze
    const hx = ex - ux * head, hy = ey - uy * head; // Pfeilkopf-Basis
    const sx0 = ax + ux * 0.18, sy0 = ay + uy * 0.18;
    const px = -uy, py = ux;
    const pts = [
      [sx0 + px * w / 2, sy0 + py * w / 2], [hx + px * w / 2, hy + py * w / 2], [hx + px * hw / 2, hy + py * hw / 2],
      [ex, ey], [hx - px * hw / 2, hy - py * hw / 2], [hx - px * w / 2, hy - py * w / 2], [sx0 - px * w / 2, sy0 - py * w / 2],
    ].map((p) => p[0].toFixed(3) + ',' + p[1].toFixed(3)).join(' ');
    return `<g opacity="0.86"><polygon points="${pts}" fill="${color}"/>
      <circle cx="${ax}" cy="${ay}" r="0.17" fill="${color}" stroke="#111" stroke-width="0.02"/>
      <text x="${ax}" y="${ay + 0.065}" text-anchor="middle" font-size="0.19" font-weight="800" fill="#111" font-family="system-ui,sans-serif">${num}</text></g>`;
  }

  // ---------- Hinweise (Top 3) ----------
  function clearHints() {
    hints = null;
    hintToken++;
  }

  function toggleHints() {
    if (!active) return;
    if (settings.mode === 'live' && !settings.liveShowTop) return;
    if (hints && samePos(hints.fen, lastState.fen)) {
      clearHints();
      setStatus('');
      drawOverlay();
      return;
    }
    showHints(lastState.fen);
  }

  function showHints(fen) {
    const token = ++hintToken;
    if (terminal(fen)) {
      hints = { fen, lines: [], open: new Set(), ex: [] };
      setStatus('');
      return;
    }
    setStatus('Engine rechnet …');
    analyze(fen, 3, true)
      .then((res) => {
        if (token !== hintToken || !lastState || !samePos(lastState.fen, fen)) return;
        hints = { fen, lines: res.lines.slice(0, 3), open: new Set(), ex: [] };
        setStatus('Tiefe ' + res.depth);
        drawOverlay();
      })
      .catch((e) => {
        if (token === hintToken) setStatus(e && /gesperrt/.test(e.message) ? 'In diesem Bereich gesperrt.' : 'Engine-Fehler: ' + (e && e.message));
      });
  }

  // ---------- Live-Bewertung ----------
  function plyFenBefore(st, i) {
    if (i > 0) return st.history[i - 1];
    if (st.startFen) return st.startFen;
    if (prevOf.has(st.history[0])) return prevOf.get(st.history[0]);
    return START_FEN;
  }

  function shouldRate(st, color) {
    if (st.rateBoth) return true;
    return color === st.mover || settings.rateOpponent;
  }

  function currentRatings(st) {
    if (!st) return [];
    const out = [];
    st.history.forEach((f, i) => {
      const r = ratings.get(i + ':' + f);
      if (r && (st.rateBoth || r.color === st.mover || settings.rateOpponent)) out.push(r);
    });
    return out;
  }

  function scheduleRatings(st) {
    if (settings.mode !== 'live') return;
    for (let i = 0; i < st.history.length; i++) {
      const key = i + ':' + st.history[i];
      if (ratings.has(key) || pendingRate.has(key)) continue;
      const before = plyFenBefore(st, i);
      const mv = findMove(before, st.history[i]);
      if (!mv) continue;
      if (!shouldRate(st, mv.color)) continue;
      pendingRate.add(key);
    }
    pumpRatings();
  }

  async function pumpRatings() {
    if (rateBusy || !pendingRate.size || !active || settings.mode !== 'live') return;
    // Neueste Züge zuerst
    const st = lastState;
    const keys = [...pendingRate].sort((a, b) => parseInt(b) - parseInt(a));
    const key = keys[0];
    pendingRate.delete(key);
    const i = parseInt(key);
    const fenAfter = key.slice(key.indexOf(':') + 1);
    if (!st || st.history[i] !== fenAfter) {
      pumpRatings();
      return;
    }
    rateBusy = true;
    renderPanel();
    try {
      const fenBefore = plyFenBefore(st, i);
      const mv = findMove(fenBefore, fenAfter);
      if (mv) {
        const before = await analyze(fenBefore, 2, false);
        const term = terminal(fenAfter);
        let afterScore = null;
        if (!term) {
          const after = await analyze(fenAfter, 1, false);
          afterScore = after.lines[0] ? after.lines[0].score : null;
        }
        const cls = SLClassify.classify(fenBefore, mv.uci, before, afterScore, term);
        ratings.set(key, { i, san: mv.san, uci: mv.uci, color: mv.color, cls, before, fenBefore, fenAfter });
        liveOpen = false;
      }
    } catch (e) {
      if (e && /gesperrt/.test(e.message)) pendingRate.clear();
    } finally {
      rateBusy = false;
    }
    renderPanel();
    drawOverlay();
    paintMoveList();
    pumpRatings();
  }

  /** Symbole in die Zugliste von chess.com einfügen (data-node="0-<ply>") */
  function paintMoveList() {
    const st = lastState;
    const live = active && settings.mode === 'live' && st;
    document.querySelectorAll('.sl-badge').forEach((el) => {
      if (!live) el.remove();
    });
    if (!live) return;
    st.history.forEach((f, i) => {
      const r = ratings.get(i + ':' + f);
      const node = document.querySelector('[data-node="0-' + i + '"]');
      if (!node) return;
      let b = node.querySelector(':scope > .sl-badge');
      if (!r || !(st.rateBoth || r.color === st.mover || settings.rateOpponent)) {
        if (b) b.remove();
        return;
      }
      const c = CATS[r.cls.cat];
      if (b && b.dataset.cat === r.cls.cat) return;
      if (!b) {
        b = document.createElement('span');
        b.className = 'sl-badge';
        node.appendChild(b);
      }
      b.dataset.cat = r.cls.cat;
      b.title = 'Schachlehrer: ' + c.label;
      b.textContent = c.sym;
      b.style.cssText =
        'display:inline-flex;align-items:center;justify-content:center;min-width:17px;height:17px;padding:0 3px;margin-left:4px;' +
        'border-radius:9px;font:800 10px/1 system-ui,sans-serif;color:#fff;vertical-align:middle;background:' + c.color;
    });
  }

  // ---------- Link "Partie analysieren" auf fertigen Partien ----------
  function updateGameLink(path) {
    const m = /^\/game\/(live|daily|computer)\/(\d+)/.exec(path);
    let show = false;
    if (m) {
      const board = getBoard();
      const game = board && getGame(board);
      try {
        show = !!(game && game.isGameOver());
      } catch (e) {}
      if (show) link.href = 'https://www.chess.com/analysis/game/' + m[1] + '/' + m[2] + '?tab=analysis';
    }
    link.classList.toggle('hidden', !show);
  }

  // ---------- Hauptschleife ----------
  let lastState = null;

  function deactivate() {
    if (active) browser.runtime.sendMessage({ type: 'cancel' }).catch(() => {});
    active = false;
    lastState = null;
    lastFen = '';
    lastHistKey = '';
    clearHints();
    pendingRate.clear();
    statusText = '';
    renderPanel();
    drawOverlay();
    paintMoveList();
  }

  function tick() {
    mount();
    const path = location.pathname;
    const chk = SLAreas.check(path, settings);
    if (path !== lastPath) {
      lastPath = path;
      if (!chk.allowed) deactivate();
    }
    updateGameLink(path.toLowerCase());
    if (!chk.allowed) {
      if (active) deactivate();
      return;
    }
    const board = getBoard();
    if (!board) {
      if (active) deactivate();
      return;
    }
    if (!active) {
      active = true;
      renderPanel();
    }
    const st = readState(board);
    if (!st.fen) return;
    lastState = st;
    if (st.fen !== lastFen) {
      if (lastFen) prevOf.set(st.fen, lastFen);
      lastFen = st.fen;
      if (hints && !samePos(hints.fen, st.fen)) {
        clearHints();
        setStatus('');
      }
    }
    // Live-Modus: automatisch Top-Züge, wenn eingeschaltet und man selbst am Zug ist
    if (settings.mode === 'live' && settings.liveShowTop && autoTopFen !== st.fen) {
      const turn = st.fen.split(' ')[1];
      if (st.rateBoth || turn === st.mover) {
        autoTopFen = st.fen;
        showHints(st.fen);
      }
    }
    const hk = st.history.length + '|' + (st.history[st.history.length - 1] || '');
    if (hk !== lastHistKey) {
      lastHistKey = hk;
      scheduleRatings(st);
      renderPanel();
    }
    drawOverlay();
    paintMoveList();
  }

  setInterval(tick, 350);
  window.addEventListener('resize', drawOverlay);
  window.addEventListener('scroll', drawOverlay, true);

  // Tastenkürzel: H = Hinweise, Esc = ausblenden
  window.addEventListener(
    'keydown',
    (e) => {
      if (!active || e.ctrlKey || e.metaKey || e.altKey) return;
      const t = e.target;
      if (t && (t.isContentEditable || /^(input|textarea|select)$/i.test(t.tagName))) return;
      if (e.key === 'h' || e.key === 'H') {
        toggleHints();
        e.preventDefault();
        e.stopPropagation();
      } else if (e.key === 'Escape' && hints) {
        clearHints();
        setStatus('');
        drawOverlay();
      }
    },
    true
  );
})();
