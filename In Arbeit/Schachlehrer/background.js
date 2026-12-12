/* Schachlehrer – Hintergrundskript: Stockfish-Engine + zweite Sicherheitsprüfung.
 * Die Engine rechnet nur für Tabs, deren AKTUELLE Adresse in einem erlaubten
 * Bereich liegt (SLAreas.checkUrl). So hilft auch ein Seitenwechsel innerhalb
 * von chess.com (ohne Neuladen) nicht, die Sperre zu umgehen.
 */
'use strict';

const ENGINE_URL = 'engine/stockfish-19-lite-single.js';

class Engine {
  constructor() {
    this.worker = null;
    this.ready = null;
    this.listener = null;
  }

  start() {
    if (this.ready) return this.ready;
    this.worker = new Worker(ENGINE_URL);
    this.worker.onmessage = (e) => {
      let line = typeof e.data === 'string' ? e.data : String(e.data);
      // Manche Builds hängen Ausgaben aneinander -> auf den eigentlichen Befehl kürzen
      const bi = line.indexOf('bestmove');
      const ii = line.indexOf('info ');
      if (bi > 0) line = line.slice(bi);
      else if (ii > 0) line = line.slice(ii);
      if (this.listener) this.listener(line.trim());
    };
    this.worker.onerror = (e) => {
      console.error('[Schachlehrer] Engine-Fehler', e.message || e);
    };
    this.ready = new Promise((resolve, reject) => {
      let stage = 0;
      // Die Engine verwirft Befehle, solange WASM noch lädt -> "uci" wiederholen, bis "uciok" kommt
      const retry = setInterval(() => stage === 0 && this.send('uci'), 400);
      const timer = setTimeout(() => {
        clearInterval(retry);
        reject(new Error('Engine startet nicht'));
      }, 20000);
      this.listener = (line) => {
        if (stage === 0 && line.endsWith('uciok')) {
          stage = 1;
          clearInterval(retry);
          this.send('setoption name Hash value 32');
          this.send('isready');
        } else if (stage === 1 && line.endsWith('readyok')) {
          stage = 2;
          clearTimeout(timer);
          this.listener = null;
          resolve();
        }
      };
      this.send('uci');
    });
    this.ready.catch(() => {
      this.ready = null;
    });
    return this.ready;
  }

  send(cmd) {
    this.worker.postMessage(cmd);
  }

  /** Analysiert eine Stellung. Score immer aus Sicht der Seite am Zug. */
  async analyze(fen, multipv, movetime) {
    await this.start();
    return new Promise((resolve) => {
      const lines = {};
      let depth = 0;
      const timer = setTimeout(() => {
        this.send('stop');
      }, movetime + 4000);
      this.listener = (line) => {
        if (line.startsWith('info ') && line.includes(' pv ')) {
          const m = parseInfo(line);
          if (m && m.multipv) {
            lines[m.multipv] = m;
            depth = Math.max(depth, m.depth || 0);
          }
        } else if (line.startsWith('bestmove')) {
          clearTimeout(timer);
          this.listener = null;
          const out = Object.keys(lines)
            .map(Number)
            .sort((a, b) => a - b)
            .map((k) => lines[k]);
          const bm = line.split(/\s+/)[1];
          resolve({ fen, depth, lines: out, bestmove: bm && bm !== '(none)' ? bm : null });
        }
      };
      this.send('setoption name MultiPV value ' + multipv);
      this.send('position fen ' + fen);
      this.send('go movetime ' + movetime);
    });
  }
}

function parseInfo(line) {
  const t = line.split(/\s+/);
  const r = { depth: 0, multipv: 1, cp: null, mate: null, pv: [] };
  for (let i = 1; i < t.length; i++) {
    const k = t[i];
    if (k === 'depth') r.depth = +t[++i];
    else if (k === 'multipv') r.multipv = +t[++i];
    else if (k === 'score') {
      const type = t[++i];
      const val = +t[++i];
      if (type === 'cp') r.cp = val;
      else if (type === 'mate') r.mate = val;
      if (t[i + 1] === 'lowerbound' || t[i + 1] === 'upperbound') return null; // unsichere Zwischenwerte
    } else if (k === 'pv') {
      r.pv = t.slice(i + 1);
      break;
    }
  }
  if (!r.pv.length) return null;
  r.move = r.pv[0];
  return r;
}

const engine = new Engine();

// Warteschlange: immer nur ein Auftrag gleichzeitig.
// Hinweis-Anfragen ("priority") kommen nach vorn.
const queue = [];
let busy = false;

function enqueue(job) {
  if (job.priority) queue.unshift(job);
  else queue.push(job);
  pump();
}

async function pump() {
  if (busy) return;
  const job = queue.shift();
  if (!job) return;
  busy = true;
  try {
    // Vor jedem Auftrag erneut prüfen, ob der Tab noch erlaubt ist.
    const ok = await tabAllowed(job.tabId);
    if (!ok) job.reject(new Error('Bereich gesperrt'));
    else job.resolve(await engine.analyze(job.fen, job.multipv, job.movetime));
  } catch (e) {
    job.reject(e);
  } finally {
    busy = false;
    pump();
  }
}

async function getSettings() {
  const r = await browser.storage.local.get('sl_settings');
  return SLAreas.mergeSettings(r.sl_settings);
}

async function tabAllowed(tabId) {
  if (tabId == null) return false;
  let tab;
  try {
    tab = await browser.tabs.get(tabId);
  } catch (e) {
    return false;
  }
  if (!tab || !tab.url) return false;
  return SLAreas.checkUrl(tab.url, await getSettings()).allowed;
}

// Aufträge aus einem Tab verwerfen (z. B. nach Seitenwechsel)
function dropTab(tabId) {
  for (let i = queue.length - 1; i >= 0; i--) {
    if (queue[i].tabId === tabId) {
      queue[i].reject(new Error('abgebrochen'));
      queue.splice(i, 1);
    }
  }
}

browser.runtime.onMessage.addListener((msg, sender) => {
  if (!msg || typeof msg !== 'object') return;
  const tabId = sender.tab ? sender.tab.id : null;

  if (msg.type === 'analyze') {
    const fen = String(msg.fen || '');
    if (!/^[1-8pnbrqkPNBRQK/]+ [wb] /.test(fen)) return Promise.reject(new Error('ungültige FEN'));
    return new Promise((resolve, reject) => {
      getSettings().then((s) => {
        enqueue({
          tabId,
          fen,
          multipv: Math.min(3, Math.max(1, msg.multipv | 0 || 1)),
          movetime: s.movetime,
          priority: !!msg.priority,
          resolve,
          reject,
        });
      });
    });
  }

  if (msg.type === 'cancel') {
    dropTab(tabId);
    return Promise.resolve(true);
  }

  if (msg.type === 'status') {
    return tabAllowed(tabId).then((allowed) => ({ allowed }));
  }
});

browser.tabs.onRemoved.addListener(dropTab);
