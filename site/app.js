'use strict';
// Reads data.json (written by tools/progress_site.py) and draws it. No dependencies, no network except that one file.
const $ = (id) => document.getElementById(id);
const STATES = ['accepted', 'in review', 'in progress', 'ready', 'blocked'];
const h = (tag, props, ...kids) => {
  const { dataset, ...rest } = props || {}, e = Object.assign(document.createElement(tag), rest);
  Object.assign(e.dataset, dataset); kids.forEach((k) => e.append(k)); return e;
};
const link = (text, href) => h('a', { textContent: text, href, rel: 'noopener' });
const ago = (iso) => { const d = Math.floor((Date.now() - Date.parse(iso)) / 864e5); return d < 1 ? 'today' : d === 1 ? 'yesterday' : d + ' days ago'; };
let data, filter = 'all';

function draw() {
  const { counts, total, items } = data;
  $('bar').replaceChildren(...STATES.filter((s) => counts[s]).map((s) => h('span', { title: `${counts[s]} ${s}` , style: `flex:${counts[s]}` , dataset: { s } })));
  $('legend').replaceChildren(...STATES.map((s) => h('li', { dataset: { s } }, h('span', { className: 'dot' }), `${counts[s] || 0} ${s}`)));
  $('filters').replaceChildren(...['all', ...STATES].map((s) => {
    const b = h('button', { textContent: s === 'all' ? `all (${total})` : s, type: 'button' });
    b.setAttribute('aria-pressed', String(filter === s)); b.onclick = () => { filter = s; draw(); }; return b;
  }));
  const shown = items.filter((i) => filter === 'all' || i.state === filter || (i.parts || []).some((x) => x.state === filter));
  $('items').replaceChildren(...(shown.length ? shown.map(item) : [h('p', { className: 'empty', textContent: 'Nothing in this state.' })]));
  $('lease').textContent = data.lease_days;
  heat(data.activity || {});
  const claims = data.claims.filter((c) => c.state === 'open');
  $('claims').replaceChildren(...(claims.length ? claims.map(claimRow) : [h('li', { className: 'empty', textContent: 'No open claims. Pick a ready item and open a claim issue.' })]));
  const prs = data.pulls.filter((p) => p.state !== 'closed' || Date.now() - Date.parse(p.updated) < 30 * 864e5);
  $('prs').replaceChildren(...(prs.length ? prs.map(prRow) : [h('li', { className: 'empty', textContent: 'No pull requests yet.' })]));
  $('stamp').textContent = 'Updated ' + ago(data.generated) + ' (' + data.generated.replace('T', ' ').replace(/\+.*/, ' UTC') + ')';
  $('note').textContent = data.note || '';
  const base = 'https://github.com/' + data.repo;
  $('repo-link').href = base; $('how-link').href = base + '/blob/main/docs/COLLABORATION.md';
}

function refs(i, meta) {
  i.claims.forEach((n) => { const c = data.claims.find((x) => x.number === n); if (c) meta.append(link(`claim #${n} · ${c.owners.join(', ')}`, c.url)); });
  i.prs.forEach((n) => { const p = data.pulls.find((x) => x.number === n); if (p) meta.append(link(`PR #${n} · ${p.state}`, p.url)); });
}

function part(x) {
  const meta = h('div', { className: 'meta' });
  if (x.waiting_on.length) meta.append(h('span', { textContent: 'waiting for ' + x.waiting_on.join(', ') }));
  refs(x, meta);
  return h('li', { dataset: { s: x.state } }, h('div', { className: 'line' }, h('strong', { textContent: x.id }),
    h('span', { className: 'scope', textContent: x.scope }), h('span', { className: 'chip', textContent: x.state }), x.lane ? h('span', { className: 'meta', textContent: x.lane }) : ''),
    h('span', { textContent: x.acceptance }), meta);
}

// A year of squares, one column per week (Monday first), shaded by the day's activity.
function heat(activity) {
  const box = $('heat'), day = 864e5, today = new Date(); today.setUTCHours(0, 0, 0, 0);
  const dow = (today.getUTCDay() + 6) % 7, start = new Date(+today - (52 * 7 + dow) * day);
  const max = Math.max(1, ...Object.values(activity)), cells = [];
  let total = 0;
  for (let i = 0; i <= 52 * 7 + dow; i++) {
    const d = new Date(+start + i * day), key = d.toISOString().slice(0, 10), n = activity[key] || 0;
    total += n;
    const lv = n === 0 ? 0 : Math.min(4, 1 + Math.floor(3 * (n - 1) / Math.max(1, max - 1) + (n > 0 && max === 1 ? 3 : 0)));
    cells.push(h('i', { title: `${key}: ${n} ${n === 1 ? 'contribution' : 'contributions'}`, dataset: { l: lv } }));
  }
  box.replaceChildren(...cells);
  $('act-total').textContent = `${total} contributions (commits and merged pull requests) in the last year`;
}

function item(i) {
  const meta = h('div', { className: 'meta' });
  if (i.waiting_on.length) meta.append(h('span', { textContent: 'waiting for ' + i.waiting_on.join(', ') }));
  if (i.tests.length) meta.append(h('span', { textContent: 'tests ' + i.tests.join(' ') }));
  refs(i, meta);
  const parts = i.parts ? h('details', {}, h('summary', { textContent: `${i.parts_accepted}/${i.parts.length} parts accepted · ${i.parts.filter((x) => x.state === 'ready').length} ready to claim` }),
    h('ul', { className: 'rows parts' }, ...i.parts.map(part))) : '';
  return h('article', { className: 'item', dataset: { s: i.state } },
    h('header', {}, h('span', { className: 'id', textContent: i.id }), h('span', { className: 'scope', textContent: i.scope }), h('span', { className: 'state', textContent: i.state })),
    h('p', { textContent: i.acceptance }), meta, parts);
}

function claimRow(c) {
  return h('li', {}, h('div', { className: 'line' }, link('#' + c.number, c.url), h('strong', { textContent: c.scope }), h('span', { textContent: c.owners.join(', ') }),
    c.stale ? h('span', { className: 'chip stale', textContent: 'idle ' + c.idle_days + ' days' }) : ''),
    h('span', { className: 'meta', textContent: 'last activity ' + ago(c.updated) }));
}

function prRow(p) {
  return h('li', { dataset: { s: p.state } }, h('div', { className: 'line' }, link('#' + p.number, p.url), h('span', { textContent: p.title }), h('span', { className: 'chip', textContent: p.state })),
    h('span', { className: 'meta', textContent: p.author + (p.scope ? ' · ' + p.scope : '') + ' · ' + ago(p.updated) }));
}

function roadmap(r) {
  $('road-note').textContent = r.note;
  const by = Object.fromEntries(r.items.map((i) => [i.id, i]));
  $('road').replaceChildren(...r.items.map((i) => h('li', { dataset: { s: 'ready' } },
    h('div', { className: 'line' }, h('strong', { textContent: i.title }), h('span', { className: 'chip', textContent: i.state })),
    h('span', { textContent: i.text }),
    i.leads_to ? h('span', { className: 'meta', textContent: 'leads to: ' + by[i.leads_to].title }) : '',
    i.after ? h('span', { className: 'meta', textContent: 'after: ' + i.after.map((x) => by[x].title).join(', ') }) : '')));
}
fetch('roadmap.json', { cache: 'no-cache' }).then((r) => r.json()).then(roadmap).catch(() => {});

fetch('data.json', { cache: 'no-cache' }).then((r) => r.json()).then((d) => { data = d; draw(); })
  .catch((e) => { $('items').textContent = 'Could not load data.json: ' + e; });
