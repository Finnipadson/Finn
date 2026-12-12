# Schachlehrer – Firefox-Add-on für chess.com

Trainingshilfe: Top-3-Züge per Knopf/`H` mit „Warum?“-Erklärung, Live-Bewertung (Brillant … Patzer) neben den Zügen.
Stand 12.12.2026: v1.0.0 fertig, in Node + auf einer Nachbildungsseite getestet. **Noch nicht in echtem Firefox auf chess.com getestet.**

## Feste Regel (nicht verhandelbar)
Läuft **nur** per Allowlist: Bots (`/play/computer`), Analyse (`/analysis`), ungewertete Puzzles (`/puzzles/learning|problem`, `/daily`), Lektionen (`/lessons`, `/drills`, `/practice`).
Partien gegen Menschen (`/game/…`, `/play/online`, Turniere, Arena), gewertete Puzzles, Rush und Battle sind **hart gesperrt** und nicht freischaltbar. Der User wollte das für Partien gegen Freunde. Das wurde zweimal abgelehnt und darf nicht eingebaut werden.
Die Sperre wird doppelt geprüft: im Content-Script (`location.pathname`) und im Hintergrund (`tabs.get(tabId).url` vor jedem Engine-Auftrag).

## Aufbau
- `manifest.json`: MV2, `gecko.id` `schachlehrer@local`, `data_collection_permissions: none`, CSP mit `'wasm-unsafe-eval'`
- `background.js`: Stockfish 19 lite-single (WASM, 1,8 MB, GPLv3) als Worker, Warteschlange, Hinweise mit Vorrang
- `shared/areas.js`: Bereiche, harte Sperre, Standard-Einstellungen (`sl_settings` in `storage.local`)
- `content/content.js`: Brett lesen, Shadow-DOM-Panel, SVG-Pfeile, Symbole in der Zugliste
- `content/explain.js`: regelbasierte Erklärungen (Gabel, Schach, Matt, Material, Retten, Drohung, Zentrum, Entwicklung …) und deutsche Notation (S/L/T/D)
- `content/classify.js`: Kategorien über den Verlust an Gewinnwahrscheinlichkeit (Lichess-Formel). best ≤0,5 %, exzellent ≤2, gut ≤5, ungenau ≤10, Fehler ≤20, sonst Patzer. „Verpasst“: vorher ≥75 %, danach 35–65 %. „Brillant“: bester Zug + Figurenopfer + danach ≥50 %. „Sehr gut“: Abstand zum zweitbesten Zug ≥15 %. Es gibt keine Buchzüge.
- `lib/chess.js`: chess.js 0.13.4, aus ESM zu einem klassischen Skript gemacht (`globalThis.SLChess`)

## chess.com-Schnittstelle (geprüft am 12.12.2026)
- Brett: `wc-chess-board` (id z. B. `board-play-computer`, `board-analysis-board`, `board-board` beim Tagespuzzle). In Firefox über `board.wrappedJSObject.game`
- `game.getFEN()`, `getHistoryFENs()` (FEN **nach** jedem Halbzug, ohne Startstellung), `getMode()` → `{name:'playing'|'analysis', usePlayingAs}`, `getPlayingAs()` (1 = Weiß, 2 = Schwarz), `getHeaders().FEN`, `isGameOver()`
- Figuren `.piece.wp.square-52` (Linie, Reihe), Markierung des letzten Zugs `.highlight.square-xy`, gedrehtes Brett hat die Klasse `flipped`
- Zugliste: `wc-move-list` → `[data-node="0-<ply>"]` (`white-move` / `black-move`)
- `/daily-chess-puzzle` leitet auf `/daily` weiter
- Notlösung, falls sich die API ändert: `fenFromDom()` liest die Stellung aus den Figuren-Divs

## Testen
- `node tests/run-tests.js`: 62 Tests (Sperre, Erklärungen, Bewertung, echtes `background.js` mit Stockfish in Node)
- `node tests/dev-server.js`, dann `http://localhost:8765/play/computer` (oder `/analysis`, `/game/live/1`, `?flip=1`, `?fen=…`): Nachbildung der Brett-API, Züge per `mockMove('e2e4')`
- Auf chess.com selbst kann man nichts einspielen, weil die CSP Anfragen an localhost blockiert
- Stockfish verwirft Befehle, solange WASM lädt → `background.js` wiederholt `uci`, bis `uciok` kommt

## Installieren (Firefox)
1. `about:debugging#/runtime/this-firefox` → „Temporäres Add-on laden…“ → `manifest.json` auswählen (ist nach einem Neustart wieder weg)
2. Dauerhaft: auf addons.mozilla.org „unlisted“ signieren lassen (`web-ext sign`, braucht einen AMO-API-Key, den legt der User selbst an)

## Ideen / offen
- Test in echtem Firefox auf chess.com (Bot, Analyse, Tagespuzzle)
- Buchzüge (kleine Eröffnungsliste)
- Bewertungsbalken
