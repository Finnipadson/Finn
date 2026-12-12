'use strict';
let settings = SLAreas.mergeSettings(null);

function save() {
  browser.storage.local.set({ sl_settings: settings });
  showTabState();
}

function render() {
  document.querySelectorAll('input[name=mode]').forEach((r) => (r.checked = r.value === settings.mode));
  document.getElementById('liveShowTop').checked = !!settings.liveShowTop;
  document.getElementById('rateOpponent').checked = !!settings.rateOpponent;
  const mt = document.getElementById('movetime');
  mt.value = settings.movetime;
  document.getElementById('mtval').textContent = (settings.movetime / 1000).toFixed(1).replace('.', ',') + ' s';

  const box = document.getElementById('areas');
  box.textContent = '';
  for (const a of SLAreas.AREAS) {
    const l = document.createElement('label');
    l.className = 'sw';
    const cb = document.createElement('input');
    cb.type = 'checkbox';
    cb.checked = !!settings.areas[a.key];
    cb.addEventListener('change', () => {
      settings.areas[a.key] = cb.checked;
      save();
    });
    const sp = document.createElement('span');
    sp.textContent = a.label;
    const sm = document.createElement('small');
    sm.textContent = a.hint;
    sp.appendChild(sm);
    l.append(cb, sp);
    box.appendChild(l);
  }
}

async function showTabState() {
  const el = document.getElementById('tabstate');
  let tab;
  try {
    [tab] = await browser.tabs.query({ active: true, currentWindow: true });
  } catch (e) {}
  if (!tab || !tab.url || !/^https?:\/\/([^/]*\.)?chess\.com\//.test(tab.url)) {
    el.className = 'state';
    el.textContent = 'Öffne chess.com, um Schachlehrer zu nutzen.';
    return;
  }
  const c = SLAreas.checkUrl(tab.url, settings);
  if (c.allowed) {
    el.className = 'state ok';
    el.textContent = '✅ Aktiv auf dieser Seite (' + c.area.label + ')';
  } else if (c.reason === 'blocked') {
    el.className = 'state block';
    el.textContent = '🔒 Gesperrt: hier sind menschliche Gegner oder Ranglisten im Spiel.';
  } else if (c.reason === 'disabled') {
    el.className = 'state off';
    el.textContent = '⏸ Bereich „' + c.area.label + '“ ist in den Einstellungen aus.';
  } else {
    el.className = 'state';
    el.textContent = 'Auf dieser Seite nicht aktiv.';
  }
}

document.querySelectorAll('input[name=mode]').forEach((r) =>
  r.addEventListener('change', () => {
    settings.mode = r.value;
    save();
  })
);
document.getElementById('liveShowTop').addEventListener('change', (e) => {
  settings.liveShowTop = e.target.checked;
  save();
});
document.getElementById('rateOpponent').addEventListener('change', (e) => {
  settings.rateOpponent = e.target.checked;
  save();
});
document.getElementById('movetime').addEventListener('input', (e) => {
  settings.movetime = +e.target.value;
  document.getElementById('mtval').textContent = (settings.movetime / 1000).toFixed(1).replace('.', ',') + ' s';
});
document.getElementById('movetime').addEventListener('change', save);

browser.storage.local.get('sl_settings').then((r) => {
  settings = SLAreas.mergeSettings(r.sl_settings);
  render();
  showTabState();
});
