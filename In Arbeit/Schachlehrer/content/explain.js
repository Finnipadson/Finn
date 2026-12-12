/* Schachlehrer – regelbasierte Erklärungen ("Warum ist der Zug gut?").
 * Braucht SLChess (lib/chess.js). Reine Logik, ohne DOM -> in Node testbar.
 */
(function () {
  const VAL = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 0 };
  const NAME = { p: 'Bauern', n: 'Springer', b: 'Läufer', r: 'Turm', q: 'Dame', k: 'König' };
  const NOM = { p: 'Bauer', n: 'Springer', b: 'Läufer', r: 'Turm', q: 'Dame', k: 'König' };
  const ART = { p: 'den', n: 'den', b: 'den', r: 'den', q: 'die', k: 'den' }; // Akkusativ
  const FILES = 'abcdefgh';

  // ---------- Hilfsfunktionen Brett ----------
  function sqToXY(sq) {
    return [FILES.indexOf(sq[0]), +sq[1] - 1];
  }
  function xyToSq(x, y) {
    return FILES[x] + (y + 1);
  }
  /** Brett als Map 'e4' -> {type,color} */
  function boardMap(chess) {
    const m = {};
    const b = chess.board(); // b[0] = Reihe 8
    for (let r = 0; r < 8; r++)
      for (let f = 0; f < 8; f++) if (b[r][f]) m[FILES[f] + (8 - r)] = b[r][f];
    return m;
  }

  /** Alle Felder, von denen Figuren der Farbe `color` das Feld `sq` angreifen. */
  function attackers(map, sq, color) {
    const [tx, ty] = sqToXY(sq);
    const res = [];
    const at = (x, y) => (x >= 0 && x < 8 && y >= 0 && y < 8 ? map[xyToSq(x, y)] : undefined);
    // Bauern
    const dir = color === 'w' ? -1 : 1; // Bauer steht eine Reihe "hinter" dem Ziel
    for (const dx of [-1, 1]) {
      const p = at(tx + dx, ty + dir);
      if (p && p.color === color && p.type === 'p') res.push(xyToSq(tx + dx, ty + dir));
    }
    // Springer
    for (const [dx, dy] of [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]]) {
      const p = at(tx + dx, ty + dy);
      if (p && p.color === color && p.type === 'n') res.push(xyToSq(tx + dx, ty + dy));
    }
    // König
    for (let dx = -1; dx <= 1; dx++)
      for (let dy = -1; dy <= 1; dy++) {
        if (!dx && !dy) continue;
        const p = at(tx + dx, ty + dy);
        if (p && p.color === color && p.type === 'k') res.push(xyToSq(tx + dx, ty + dy));
      }
    // Linien
    const rays = [
      [1, 0, 'rq'], [-1, 0, 'rq'], [0, 1, 'rq'], [0, -1, 'rq'],
      [1, 1, 'bq'], [1, -1, 'bq'], [-1, 1, 'bq'], [-1, -1, 'bq'],
    ];
    for (const [dx, dy, types] of rays) {
      let x = tx + dx, y = ty + dy;
      while (x >= 0 && x < 8 && y >= 0 && y < 8) {
        const p = map[xyToSq(x, y)];
        if (p) {
          if (p.color === color && types.includes(p.type)) res.push(xyToSq(x, y));
          break;
        }
        x += dx;
        y += dy;
      }
    }
    return res;
  }

  /** Figuren von `color`, die "hängen": angegriffen und ungedeckt oder von billigerer Figur angegriffen. */
  function hangingPieces(map, color) {
    const them = color === 'w' ? 'b' : 'w';
    const out = [];
    for (const sq in map) {
      const p = map[sq];
      if (p.color !== color || p.type === 'k') continue;
      const att = attackers(map, sq, them);
      if (!att.length) continue;
      const def = attackers(map, sq, color);
      if (!def.length || cheapestAttacker(map, att, true) < VAL[p.type]) out.push(sq);
    }
    return out;
  }

  /** Wert des billigsten Angreifers. Ist das Feld gedeckt, zählt der König nicht (er darf nicht schlagen). */
  function cheapestAttacker(map, att, defended) {
    const vals = att.filter((s) => !(defended && map[s].type === 'k')).map((s) => (map[s].type === 'k' ? 100 : VAL[map[s].type]));
    return vals.length ? Math.min(...vals) : Infinity;
  }

  /** Englische SAN -> deutsche Figurenbuchstaben (S, L, T, D, K) */
  function de(san) {
    return String(san).replace(/[NBRQ]/g, (c) => ({ N: 'S', B: 'L', R: 'T', Q: 'D' })[c]);
  }

  function material(map, color) {
    let s = 0;
    for (const sq in map) if (map[sq].color === color) s += VAL[map[sq].type];
    return s;
  }

  function uciToObj(uci) {
    return { from: uci.slice(0, 2), to: uci.slice(2, 4), promotion: uci[4] || undefined };
  }

  /** Spielt eine UCI-Zugfolge und liefert SAN-Liste (bricht bei Fehler ab). */
  function pvToSan(fen, pv, max) {
    const c = new SLChess(fen);
    const out = [];
    for (const u of pv.slice(0, max || 8)) {
      const m = c.move(uciToObj(u));
      if (!m) break;
      out.push(de(m.san));
    }
    return out;
  }

  /** Formatiert eine PV-Liste mit Zugnummern: "12. Sf3 Lg4 13. h3" */
  function formatLine(fen, sans) {
    const parts = fen.split(' ');
    let num = +parts[5] || 1;
    let white = parts[1] === 'w';
    const out = [];
    sans.forEach((s, i) => {
      if (white) out.push(num + '. ' + s);
      else out.push(i === 0 ? num + '... ' + s : s);
      if (!white) num++;
      white = !white;
    });
    return out.join(' ');
  }

  // ---------- Bewertung als Text ----------
  /** score: {cp, mate} aus Sicht Weiß */
  function evalText(score) {
    if (!score) return '–';
    if (score.mate != null) {
      if (score.mate === 0) return '#';
      return (score.mate > 0 ? '+' : '−') + 'M' + Math.abs(score.mate);
    }
    const v = score.cp / 100;
    const s = Math.abs(v).toFixed(2).replace('.', ',');
    return (v > 0.004 ? '+' : v < -0.004 ? '−' : '') + s;
  }

  function evalWords(score) {
    if (!score) return '';
    if (score.mate != null) {
      if (score.mate === 0) return 'Schachmatt';
      return (score.mate > 0 ? 'Weiß' : 'Schwarz') + ' setzt in ' + Math.abs(score.mate) + ' Zügen matt';
    }
    const v = score.cp / 100;
    const a = Math.abs(v);
    const side = v > 0 ? 'Weiß' : 'Schwarz';
    if (a < 0.35) return 'Ausgeglichen';
    if (a < 1) return side + ' steht etwas besser';
    if (a < 2.5) return side + ' steht klar besser';
    return side + ' steht auf Gewinn';
  }

  // Score aus Sicht des Ziehenden in "Bauern" (Matt = ±100)
  function moverPawns(score, moverColor) {
    if (!score) return 0;
    const sign = moverColor === 'w' ? 1 : -1;
    if (score.mate != null) return (score.mate > 0 ? 100 : score.mate < 0 ? -100 : 0) * sign;
    return (score.cp / 100) * sign;
  }

  // ---------- Erklärung ----------
  /**
   * fen: Stellung vor dem Zug
   * line: {move (uci), pv: [uci...], score: {cp|mate aus Sicht Weiß}}
   * others: die anderen Kandidaten (für "mit Abstand bester Zug")
   * Liefert {san, eval, evalWords, reasons: [string], line: string}
   */
  function explain(fen, line, others) {
    const c = new SLChess(fen);
    const mover = c.turn();
    const them = mover === 'w' ? 'b' : 'w';
    const before = boardMap(c);
    const hangBefore = hangingPieces(before, mover);
    const theirHangBefore = hangingPieces(before, them);
    const moveNo = +fen.split(' ')[5] || 1;

    const m = c.move(uciToObj(line.move));
    if (!m) return { san: line.move, eval: evalText(line.score), evalWords: evalWords(line.score), reasons: [], line: '' };
    const after = boardMap(c);
    const reasons = [];
    const piece = m.piece;
    const pName = NOM[piece];

    // 1) Matt
    if (c.in_checkmate()) reasons.push('Schachmatt – die Partie ist sofort gewonnen!');
    else if (line.score && line.score.mate != null && moverPawns(line.score, mover) > 0) {
      reasons.push('Erzwingt Matt in ' + Math.abs(line.score.mate) + ' – egal, was der Gegner macht.');
    }

    // 2) Schlagen
    if (m.captured) {
      const capVal = VAL[m.captured];
      const defended = attackers(after, m.to, them).length > 0;
      if (!defended) reasons.push('Schlägt ' + ART[m.captured] + ' ungedeckten ' + NAME[m.captured] + ' auf ' + m.to + ' – gratis Material.');
      else if (capVal > VAL[piece]) reasons.push('Schlägt ' + ART[m.captured] + ' ' + NAME[m.captured] + ' mit einer billigeren Figur (' + pName + ') – lohnender Tausch.');
      else if (capVal === VAL[piece]) reasons.push('Tauscht ' + NOM[piece] + ' gegen ' + NOM[m.captured] + '.');
      else reasons.push('Schlägt ' + ART[m.captured] + ' ' + NAME[m.captured] + ' auf ' + m.to + '.');
    }

    // 3) Umwandlung
    if (m.promotion) reasons.push('Wandelt den Bauern in eine ' + (m.promotion === 'q' ? 'Dame' : NAME[m.promotion]) + ' um.');

    // 4) Schach
    if (c.in_check() && !c.in_checkmate()) reasons.push('Gibt Schach – der Gegner muss reagieren und hat keine Zeit für eigene Pläne.');

    // 5) Rochade
    if (m.flags.includes('k') || m.flags.includes('q')) reasons.push('Rochade: bringt den König in Sicherheit und aktiviert den Turm.');

    // 6) Gabel / Doppelangriff durch die gezogene Figur
    const attacked = [];
    for (const sq in after) {
      const p = after[sq];
      if (p.color !== them) continue;
      if (!attackers(after, sq, mover).includes(m.to)) continue;
      const defended = attackers(after, sq, them).length > 0;
      if (p.type === 'k' || VAL[p.type] > VAL[piece] || !defended) attacked.push(sq);
    }
    if (attacked.length >= 2 && !attackers(after, m.to, them).length) {
      const names = attacked.map((sq) => (after[sq].type === 'k' ? 'König' : NAME[after[sq].type]) + ' (' + sq + ')');
      reasons.push('Gabel! ' + (piece === 'q' ? 'Die ' : 'Der ') + pName + ' greift gleichzeitig ' + names.join(' und ') + ' an.');
    } else if (attacked.length === 1 && after[attacked[0]].type !== 'k' && !c.in_check()) {
      const sq = attacked[0];
      if (!theirHangBefore.includes(sq)) reasons.push('Greift ' + ART[after[sq].type] + ' ' + NAME[after[sq].type] + ' auf ' + sq + ' an.');
    }

    // 7) Rettet eine hängende Figur
    if (hangBefore.length) {
      const hangAfter = hangingPieces(after, mover);
      const saved = hangBefore.filter((sq) => (sq === m.from ? !hangAfter.includes(m.to) : !hangAfter.includes(sq) && after[sq]));
      if (saved.length) {
        const sq = saved[0];
        const t = before[sq].type;
        reasons.push('Rettet ' + ART[t] + ' angegriffenen ' + NAME[t] + (sq === m.from ? '' : ' auf ' + sq) + '.');
      }
    }

    // 8) Neue Drohung (was könnte man als Nächstes schlagen?)
    if (!c.in_check()) {
      const theirHangAfter = hangingPieces(after, them).filter((sq) => !theirHangBefore.includes(sq));
      const fresh = theirHangAfter.filter((sq) => !attacked.includes(sq));
      if (fresh.length) {
        const t = after[fresh[0]].type;
        reasons.push('Droht, ' + ART[t] + ' ' + NAME[t] + ' auf ' + fresh[0] + ' zu gewinnen.');
      }
    }

    // 9) Material über die Engine-Folge
    if (line.pv && line.pv.length >= 2) {
      const sim = new SLChess(fen);
      const startMat = material(before, mover) - material(before, them);
      let endMat = startMat;
      const n = Math.min(line.pv.length, 6);
      for (let i = 0; i < n; i++) {
        if (!sim.move(uciToObj(line.pv[i]))) break;
        if (i % 2 === 1 || i === n - 1) {
          const bm = boardMap(sim);
          endMat = material(bm, mover) - material(bm, them);
        }
      }
      const diff = endMat - startMat;
      const mp = moverPawns(line.score, mover);
      if (diff >= 2 && !m.captured) reasons.push('Gewinnt nach der Folge Material (etwa ' + diff + ' Bauerneinheiten).');
      else if (diff <= -2 && mp > -0.5) reasons.push('Opfert Material (' + Math.abs(diff) + ' Bauerneinheiten) – bekommt dafür Angriff bzw. Initiative.');
    }

    // 10) Positionelles
    if (piece === 'p' && ['d4', 'e4', 'd5', 'e5'].includes(m.to) && moveNo <= 12 && !m.captured)
      reasons.push('Besetzt das Zentrum und gibt den Figuren mehr Raum.');
    if ((piece === 'n' || piece === 'b') && moveNo <= 15 && m.from[1] === (mover === 'w' ? '1' : '8'))
      reasons.push('Entwickelt eine Figur – im Eröffnungsteil wichtig.');
    if (piece === 'p' && !m.captured && isPassed(after, m.to, mover)) reasons.push('Schiebt einen Freibauern Richtung Umwandlung.');

    // 11) Abstand zu den Alternativen
    if (others && others.length) {
      const me = moverPawns(line.score, mover);
      const best = Math.max(...others.map((o) => moverPawns(o.score, mover)));
      if (me - best >= 1.5) reasons.push('Mit Abstand der beste Zug – die Alternativen sind deutlich schlechter.');
    }

    if (!reasons.length) reasons.push('Ruhiger Verbesserungszug: stellt die Figuren besser, ohne etwas herzugeben.');

    const sans = pvToSan(fen, line.pv || [line.move], 8);
    return {
      san: de(m.san),
      eval: evalText(line.score),
      evalWords: evalWords(line.score),
      reasons,
      line: formatLine(fen, sans),
    };
  }

  function isPassed(map, sq, color) {
    const [x, y] = sqToXY(sq);
    const dir = color === 'w' ? 1 : -1;
    for (let yy = y + dir; yy >= 0 && yy < 8; yy += dir)
      for (let xx = x - 1; xx <= x + 1; xx++) {
        if (xx < 0 || xx > 7) continue;
        const p = map[xyToSq(xx, yy)];
        if (p && p.type === 'p' && p.color !== color) return false;
      }
    return true;
  }

  globalThis.SLExplain = {
    explain,
    evalText,
    evalWords,
    pvToSan,
    formatLine,
    boardMap,
    attackers,
    hangingPieces,
    uciToObj,
    cheapestAttacker,
    de,
    moverPawns,
    VAL,
  };
})();
