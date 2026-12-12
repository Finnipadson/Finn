/* Schachlehrer – Zugbewertung (Brillant … Patzer).
 * Grundlage: Verlust an Gewinnwahrscheinlichkeit gegenüber dem besten Zug.
 * Reine Logik, ohne DOM -> in Node testbar. Braucht SLChess + SLExplain.
 */
(function () {
  const CATS = {
    brilliant: { label: 'Brillant', sym: '!!', color: '#1fb5a1' },
    great: { label: 'Sehr gut', sym: '!', color: '#5b8fc7' },
    best: { label: 'Bester Zug', sym: '★', color: '#7fb341' },
    excellent: { label: 'Exzellent', sym: '✓', color: '#8fbf55' },
    good: { label: 'Gut', sym: '✓', color: '#91a888' },
    inaccuracy: { label: 'Ungenau', sym: '?!', color: '#e9b93a' },
    mistake: { label: 'Fehler', sym: '?', color: '#f08c3a' },
    miss: { label: 'Verpasst', sym: '✗', color: '#ef6a5a' },
    blunder: { label: 'Patzer', sym: '??', color: '#e23b2e' },
  };
  const ORDER = ['brilliant', 'great', 'best', 'excellent', 'good', 'inaccuracy', 'mistake', 'miss', 'blunder'];

  /** Gewinnwahrscheinlichkeit 0..100 aus Sicht des Ziehenden */
  function winPct(score, moverColor) {
    if (!score) return 50;
    const sign = moverColor === 'w' ? 1 : -1;
    if (score.mate != null) {
      if (score.mate === 0) return 50; // sollte nicht vorkommen
      return score.mate * sign > 0 ? 100 : 0;
    }
    const cp = Math.max(-2000, Math.min(2000, score.cp * sign));
    return 50 + 50 * (2 / (1 + Math.exp(-0.00368208 * cp)) - 1);
  }

  /** Opfer? gezogene Figur (kein Bauer) steht danach angreifbar und schlecht gedeckt */
  function isSacrifice(fen, uci) {
    const E = SLExplain;
    const c = new SLChess(fen);
    const mover = c.turn();
    const them = mover === 'w' ? 'b' : 'w';
    const m = c.move(E.uciToObj(uci));
    if (!m || m.piece === 'p' || m.piece === 'k') return false;
    const map = E.boardMap(c);
    const att = E.attackers(map, m.to, them);
    if (!att.length) return false;
    const myVal = E.VAL[m.piece];
    const gained = m.captured ? E.VAL[m.captured] : 0;
    if (gained >= myVal) return false;
    const def = E.attackers(map, m.to, mover);
    if (!def.length) return true;
    return E.cheapestAttacker(map, att, true) < myVal;
  }

  /**
   * fenBefore: Stellung vor dem Zug, uci: gespielter Zug
   * before: Engine-Ergebnis für fenBefore (lines[0] = bester, lines[1] = zweitbester), Scores aus Sicht Weiß
   * afterScore: Score nach dem Zug aus Sicht Weiß (null wenn Partie vorbei -> afterTerminal)
   * afterTerminal: 'mate' | 'draw' | null
   * Liefert {cat, loss, wpBefore, wpAfter, bestUci}
   */
  function classify(fenBefore, uci, before, afterScore, afterTerminal) {
    const mover = fenBefore.split(' ')[1];
    const lines = (before && before.lines) || [];
    const best = lines[0];
    const second = lines[1];
    const wpBest = best ? winPct(best.score, mover) : 50;
    let wpAfter;
    if (afterTerminal === 'mate') wpAfter = 100;
    else if (afterTerminal === 'draw') wpAfter = 50;
    else wpAfter = winPct(afterScore, mover);
    const loss = Math.max(0, wpBest - wpAfter);
    const isBest = !!best && (best.move === uci || loss < 0.5);
    let cat;

    if (isBest) {
      const sac = isSacrifice(fenBefore, uci);
      if (sac && wpAfter >= 50 && wpBest < 97) cat = 'brilliant';
      else if (second && wpBest - winPct(second.score, mover) >= 15 && wpAfter >= 35) cat = 'great';
      else cat = 'best';
    } else if (loss <= 2) cat = 'excellent';
    else if (loss <= 5) cat = 'good';
    else if (loss <= 10) cat = 'inaccuracy';
    else if (wpBest >= 75 && wpAfter >= 35 && wpAfter <= 65) cat = 'miss'; // Gewinnchance verpasst
    else if (loss <= 20) cat = 'mistake';
    else cat = 'blunder';

    return { cat, loss, wpBest, wpAfter, bestUci: best ? best.move : null };
  }

  globalThis.SLClassify = { CATS, ORDER, classify, winPct, isSacrifice };
})();
