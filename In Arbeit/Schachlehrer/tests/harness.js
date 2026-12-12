/* Test-Harness: lädt die Add-on-Skripte in Node.
 * - Worker-Ersatz startet die echte Stockfish-Datei aus engine/
 * - browser.* wird simuliert (storage, tabs, runtime)
 * Benutzt von run-tests.js und dev-server.js.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const ROOT = path.join(__dirname, '..');

function loadScript(rel, ctx) {
  const code = fs.readFileSync(path.join(ROOT, rel), 'utf8');
  vm.runInContext(code, ctx, { filename: rel });
}

function makeContext(extra) {
  const ctx = vm.createContext(Object.assign({ console, setTimeout, clearTimeout, setInterval, clearInterval, URL, Promise }, extra || {}));
  ctx.globalThis = ctx;
  return ctx;
}

/** Logik-Skripte (chess.js, Bereiche, Erklärung, Bewertung) */
function loadLogic() {
  const ctx = makeContext();
  for (const f of ['lib/chess.js', 'shared/areas.js', 'content/explain.js', 'content/classify.js']) loadScript(f, ctx);
  return ctx;
}

class NodeWorker {
  constructor(rel) {
    const enginePath = path.join(ROOT, rel);
    const engine = require(enginePath)();
    this.engine = engine;
    this.onmessage = null;
    engine.listener = (line) => this.onmessage && this.onmessage({ data: line });
  }
  postMessage(cmd) {
    this.engine.processCommand(cmd);
  }
}

/** background.js mit simuliertem browser-Objekt. tabUrl(tabId) liefert die "aktuelle" Adresse. */
function loadBackground(opts) {
  const store = { sl_settings: opts.settings || null };
  let onMessage = null;
  const browser = {
    storage: { local: { get: async (k) => ({ [k]: store[k] }), set: async (o) => Object.assign(store, o) } },
    tabs: {
      get: async (id) => ({ id, url: opts.tabUrl(id) }),
      onRemoved: { addListener() {} },
    },
    runtime: { onMessage: { addListener: (fn) => (onMessage = fn) } },
  };
  const ctx = makeContext({ browser, Worker: NodeWorker });
  loadScript('shared/areas.js', ctx);
  loadScript('background.js', ctx);
  return {
    store,
    send: (msg, tabId) => onMessage(msg, { tab: { id: tabId == null ? 1 : tabId } }),
  };
}

module.exports = { loadLogic, loadBackground, ROOT };
