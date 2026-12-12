/* Schachlehrer – Bereiche, in denen das Add-on laufen darf.
 * Wird von background.js, content.js und dem Popup gemeinsam benutzt.
 *
 * Grundsatz: Allowlist. Läuft NUR auf Seiten, die eindeutig keinen
 * menschlichen Gegner haben. Alles Unbekannte ist aus.
 * Die harte Sperre (SL_HARD_BLOCK) gilt immer und ist nicht abschaltbar.
 */
(function () {
  const AREAS = [
    {
      key: 'bots',
      label: 'Gegen Computer / Bots',
      hint: 'chess.com/play/computer',
      test: (p) => /^\/play\/computer(\/|$)/.test(p),
    },
    {
      key: 'analysis',
      label: 'Analyse-Brett',
      hint: 'chess.com/analysis – auch fertige Partien',
      test: (p) => /^\/analysis(\/|$)/.test(p),
    },
    {
      key: 'puzzles',
      label: 'Ungewertete Puzzles',
      hint: 'Lernmodus, Tagespuzzle',
      test: (p) =>
        /^\/puzzles\/(learning|problem)(\/|$)/.test(p) ||
        /^\/(daily|daily-chess-puzzle)(\/|$)/.test(p),
    },
    {
      key: 'lessons',
      label: 'Lektionen & Übungen',
      hint: 'chess.com/lessons, /drills, /practice',
      test: (p) => /^\/(lessons|drills|practice)(\/|$)/.test(p),
    },
  ];

  // Immer gesperrt: alles mit (möglichen) menschlichen Gegnern oder Ranglisten.
  const HARD_BLOCK = [
    /^\/game\//, // laufende/fertige Live- & Tagespartien
    /^\/live/,
    /^\/play\/(?!computer(\/|$))/, // /play/online, /play/arena, ...
    /^\/games\//,
    /tournament/i,
    /arena/i,
    /^\/puzzles\/(rated|rush|battle)/,
    /^\/puzzles\/?$/, // Standard-Puzzles sind gewertet
    /^\/vote-chess/,
    /^\/variants/,
    /^\/4-player/,
    /^\/club\/.*\/match/,
  ];

  const DEFAULT_SETTINGS = {
    areas: { bots: true, analysis: true, puzzles: true, lessons: true },
    mode: 'hints', // 'hints' | 'live'
    liveShowTop: false, // Top-Züge im Live-Modus zusätzlich anzeigen
    rateOpponent: false, // auch Züge des Bots bewerten
    movetime: 1000, // ms pro Stellung
    panelCollapsed: false,
  };

  function mergeSettings(s) {
    const d = JSON.parse(JSON.stringify(DEFAULT_SETTINGS));
    if (!s || typeof s !== 'object') return d;
    for (const k of Object.keys(d)) {
      if (k === 'areas') d.areas = Object.assign(d.areas, s.areas || {});
      else if (s[k] !== undefined) d[k] = s[k];
    }
    d.movetime = Math.min(5000, Math.max(200, Number(d.movetime) || 1000));
    return d;
  }

  function isHardBlocked(path) {
    return HARD_BLOCK.some((re) => re.test(path));
  }

  /** Liefert {allowed, area, reason} für einen Pfad (location.pathname). */
  function check(path, settings) {
    path = String(path || '/').toLowerCase();
    if (isHardBlocked(path)) return { allowed: false, area: null, reason: 'blocked' };
    const area = AREAS.find((a) => a.test(path));
    if (!area) return { allowed: false, area: null, reason: 'unknown' };
    const s = mergeSettings(settings);
    if (!s.areas[area.key]) return { allowed: false, area, reason: 'disabled' };
    return { allowed: true, area, reason: 'ok' };
  }

  function checkUrl(url, settings) {
    let u;
    try {
      u = new URL(url);
    } catch (e) {
      return { allowed: false, area: null, reason: 'unknown' };
    }
    if (!/(^|\.)chess\.com$/.test(u.hostname)) return { allowed: false, area: null, reason: 'unknown' };
    return check(u.pathname, settings);
  }

  globalThis.SLAreas = { AREAS, DEFAULT_SETTINGS, mergeSettings, check, checkUrl, isHardBlocked };
})();
