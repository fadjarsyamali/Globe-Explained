#!/usr/bin/env node
// Red Ticker graphics renderer.
//   node render.js                 -> render every job in jobs/ and rebuild out/_overview.png
//   node render.js jobs/lf-01.json -> render one job file (overview is rebuilt too)
//   node render.js --list          -> list template names
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const { baseCss, esc } = require('./src/brand');
const templates = require('./src/templates');

const ROOT = __dirname;
const OUT = path.join(ROOT, 'out');
const BUILD = path.join(ROOT, '.build');

async function renderItem(page, item) {
  const tpl = templates[item.template];
  if (!tpl) throw new Error(`Unknown template "${item.template}". Run: node render.js --list`);
  const t = tpl(item.props || {});
  const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>${baseCss(t.w, t.h, t.transparent ? 'transparent' : '#0A0A0A')}${t.css || ''}</style></head><body>${t.html}</body></html>`;
  const tmp = path.join(BUILD, 'page.html');
  fs.writeFileSync(tmp, html);
  await page.setViewportSize({ width: t.w, height: t.h });
  await page.goto('file://' + tmp);
  await page.evaluate(() => document.fonts.ready);
  // Auto-fit: shrink text that overflows its box ([data-fit]) or a max width ([data-fit-w]).
  await page.evaluate(() => {
    const shrink = (el, over) => { let s = parseFloat(getComputedStyle(el).fontSize); while (over() && s > 16) { s -= 2; el.style.fontSize = s + 'px'; } };
    document.querySelectorAll('[data-fit]').forEach((el) => {
      const inner = el.firstElementChild || el;
      shrink(el, () => inner.scrollWidth > el.clientWidth + 1 || inner.getBoundingClientRect().height > el.clientHeight + 1);
    });
    document.querySelectorAll('[data-fit-w]').forEach((el) => { const max = +el.dataset.fitW; shrink(el, () => el.getBoundingClientRect().width > max); });
  });
  const out = path.join(OUT, item.out);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  await page.screenshot({ path: out, omitBackground: !!t.transparent, clip: { x: 0, y: 0, width: t.w, height: t.h } });
  // [data-measure]: save the box and the right edge of every character (used for the typing effect).
  const m = await page.evaluate(() => {
    const el = document.querySelector('[data-measure]');
    if (!el) return null;
    const box = el.getBoundingClientRect(), edges = [], range = document.createRange();
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      for (let i = 0; i < n.length; i++) {
        range.setStart(n, i); range.setEnd(n, i + 1);
        const r = range.getBoundingClientRect();
        if (r.width > 0) edges.push(Math.round(r.right));
      }
    }
    return { left: Math.round(box.left), right: Math.round(box.right), top: Math.round(box.top), bottom: Math.round(box.bottom), edges };
  });
  if (m) fs.writeFileSync(out.replace(/\.png$/, '.json'), JSON.stringify(m));
  return { out, w: t.w, h: t.h, transparent: !!t.transparent };
}

function walk(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? (d.name.startsWith('_') ? [] : walk(p)) : d.name.endsWith('.png') && !d.name.startsWith('_') ? [p] : [];
  });
}

async function overview(page) {
  const files = walk(OUT).sort();
  const groups = {};
  for (const f of files) (groups[path.relative(OUT, path.dirname(f)) || '.'] ||= []).push(f);
  const thumbs = files.filter((f) => /thumb/.test(path.basename(f)));
  const tile = (f) => `<figure><div class="img"><img src="file://${f}"></div><figcaption>${esc(path.relative(OUT, f))}</figcaption></figure>`;
  const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>${baseCss(2400, 100, '#14181d')}
html,body{height:auto;overflow:visible} body{padding:50px}
h1{font:900 56px Inter} h2{font:800 34px Inter;margin:44px 0 18px;color:#FFD400}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:26px}
figure .img{height:300px;display:flex;align-items:center;justify-content:center;background:repeating-conic-gradient(#2a2f36 0 25%,#1f242a 0 50%) 0 0/28px 28px;border:2px solid #2d333c}
figure img{max-width:100%;max-height:100%}
figcaption{font:500 20px 'JetBrains Mono';color:#8A9099;margin-top:8px}
.small{display:flex;flex-wrap:wrap;gap:28px} .small img{width:160px;height:90px;display:block} .small div{font:500 14px 'JetBrains Mono';color:#8A9099;width:160px;margin-top:4px;word-break:break-all}
</style></head><body><h1>RED TICKER · Graphics overview</h1>
${Object.entries(groups).map(([g, fs_]) => `<h2>${esc(g)}</h2><div class="grid">${fs_.map(tile).join('')}</div>`).join('')}
<h2>Thumbnail 160×90 legibility test (this is how they look in search on a phone)</h2>
<div class="small">${thumbs.map((f) => `<div><img src="file://${f}"><div>${esc(path.basename(f))}</div></div>`).join('')}</div>
</body></html>`;
  const tmp = path.join(BUILD, 'overview.html');
  fs.writeFileSync(tmp, html);
  await page.setViewportSize({ width: 2400, height: 1000 });
  await page.goto('file://' + tmp);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForLoadState('networkidle');
  await page.screenshot({ path: path.join(OUT, '_overview.png'), fullPage: true });
}

(async () => {
  const args = process.argv.slice(2);
  if (args.includes('--list')) { console.log(Object.keys(templates).join('\n')); return; }
  const quiet = args.includes('--quiet');
  const noOverview = args.includes('--no-overview');
  const files = args.filter((a) => !a.startsWith('--'));
  const jobFiles = files.length ? files : fs.readdirSync(path.join(ROOT, 'jobs')).filter((f) => f.endsWith('.json')).map((f) => path.join('jobs', f));
  fs.mkdirSync(BUILD, { recursive: true });
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  let n = 0;
  for (const jf of jobFiles) {
    const job = JSON.parse(fs.readFileSync(path.resolve(ROOT, jf), 'utf8'));
    for (const item of job.items) {
      const r = await renderItem(page, item);
      n++;
      if (!quiet) console.log(`✓ ${path.relative(ROOT, r.out)}  ${r.w}×${r.h}${r.transparent ? '  (transparent)' : ''}`);
    }
  }
  if (!noOverview) await overview(page);
  console.log(`\n${n} graphics rendered.${noOverview ? '' : ' Overview: out/_overview.png'}`);
  await browser.close();
})().catch((e) => { console.error(e.message); process.exit(1); });
