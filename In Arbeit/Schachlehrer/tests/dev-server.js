/* Test-Server für UI-Tests ohne Firefox: node tests/dev-server.js [port]
 * - POST /analyze  -> echtes background.js + Stockfish in Node (prüft die mitgeschickte Seiten-URL)
 * - GET  /files/<pfad> -> Dateien des Add-ons (zum Einspielen in eine Testseite)
 * Nur für die Entwicklung; nicht Teil des Add-ons.
 */
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');
const { loadBackground, ROOT } = require('./harness');

const port = +process.argv[2] || 8765;
let currentUrl = '';
const bg = loadBackground({ tabUrl: () => currentUrl });

http
  .createServer((req, res) => {
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Headers', 'content-type');
    if (req.method === 'OPTIONS') return res.end();
    if (req.method === 'POST' && req.url === '/analyze') {
      let body = '';
      req.on('data', (d) => (body += d));
      req.on('end', async () => {
        try {
          const msg = JSON.parse(body);
          currentUrl = msg.url || '';
          const r = await bg.send(msg, 1);
          res.setHeader('content-type', 'application/json');
          res.end(JSON.stringify(r));
        } catch (e) {
          res.statusCode = 403;
          res.end(String(e && e.message));
        }
      });
      return;
    }
    if (req.url.startsWith('/files/')) {
      const f = path.join(ROOT, decodeURIComponent(req.url.slice(7).split('?')[0]));
      if (!f.startsWith(ROOT) || !fs.existsSync(f)) {
        res.statusCode = 404;
        return res.end();
      }
      res.setHeader('content-type', f.endsWith('.js') ? 'text/javascript; charset=utf-8' : f.endsWith('.css') ? 'text/css' : f.endsWith('.svg') ? 'image/svg+xml' : f.endsWith('.html') ? 'text/html; charset=utf-8' : 'text/plain; charset=utf-8');
      return res.end(fs.readFileSync(f));
    }
    // Alle anderen Pfade: Testseite (Pfad bestimmt den Bereich, z. B. /play/computer, /analysis, /game/live/1)
    res.setHeader('content-type', 'text/html; charset=utf-8');
    res.end(fs.readFileSync(path.join(__dirname, 'mock.html')));
  })
  .listen(port, () => console.log('Schachlehrer-Testserver auf http://localhost:' + port));
