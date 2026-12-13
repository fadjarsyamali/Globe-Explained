// Red Ticker brand tokens and shared helpers for every template.
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');

const C = {
  red: '#E10600',      // Ticker Red: opinion, drama, logo
  black: '#0A0A0A',    // Studio Black: backgrounds
  yellow: '#FFD400',   // Siren Yellow: one highlighted word, WHAT IF
  white: '#FFFFFF',    // Flash White: main text
  gunmetal: '#1E2329', // Gunmetal: panels, lower-thirds
  cyan: '#00D4FF',     // Wire Cyan: verified FACT
  smoke: '#8A9099',    // Smoke Grey: sources, small labels
};

const fontUrl = (f) => 'file://' + path.join(ROOT, 'fonts', f);

function baseCss(w, h, bg) {
  return `
@font-face{font-family:Anton;font-weight:400;src:url(${fontUrl('anton-latin-400-normal.woff2')})}
@font-face{font-family:Inter;font-weight:500;src:url(${fontUrl('inter-latin-500-normal.woff2')})}
@font-face{font-family:Inter;font-weight:800;src:url(${fontUrl('inter-latin-800-normal.woff2')})}
@font-face{font-family:Inter;font-weight:900;src:url(${fontUrl('inter-latin-900-normal.woff2')})}
@font-face{font-family:'JetBrains Mono';font-weight:500;src:url(${fontUrl('jetbrains-mono-latin-500-normal.woff2')})}
@font-face{font-family:'JetBrains Mono';font-weight:700;src:url(${fontUrl('jetbrains-mono-latin-700-normal.woff2')})}
@font-face{font-family:Montserrat;font-weight:900;src:url(${fontUrl('montserrat-latin-900-normal.woff2')})}
:root{${Object.entries(C).map(([k, v]) => `--${k}:${v}`).join(';')}}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:${w}px;height:${h}px;overflow:hidden;background:${bg || 'transparent'}}
body{position:relative;font-family:Inter,sans-serif;font-weight:500;color:#fff;-webkit-font-smoothing:antialiased}
.abs{position:absolute}
.anton{font-family:Anton,sans-serif;font-weight:400;text-transform:uppercase;line-height:.95;letter-spacing:-.005em}
.mono{font-family:'JetBrains Mono',monospace}
.acc-yellow{color:var(--yellow)} .acc-red{color:var(--red)} .acc-cyan{color:var(--cyan)}
.grid-bg{background-image:linear-gradient(rgba(255,255,255,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.045) 1px,transparent 1px);background-size:48px 48px}
.top{z-index:3}
.vignette::after{content:'';position:absolute;inset:0;pointer-events:none;z-index:2;background:radial-gradient(ellipse at center,transparent 55%,rgba(0,0,0,.6) 100%)}
`;
}

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// Text markup: *word* = accent colour, new lines = <br>.
const rich = (s, accent = 'yellow') =>
  esc(s).replace(/\*([^*]+)\*/g, `<span class="acc-${accent}">$1</span>`).replace(/\n/g, '<br>');

let uid = 0;

// Logo mark: a red ticker bar with ticker lines and a play triangle cut out.
function mark(width, color = C.red) {
  const id = 'm' + uid++;
  const h = Math.round((width * 80) / 120);
  return `<svg width="${width}" height="${h}" viewBox="0 0 120 80" style="display:block">
<defs><mask id="${id}"><rect width="120" height="80" fill="#fff"/>
<path d="M71 22 L71 58 L101 40 Z" fill="#000"/>
<rect x="14" y="29" width="42" height="8" fill="#000"/>
<rect x="14" y="44" width="27" height="8" fill="#000"/></mask></defs>
<rect x="0" y="8" width="120" height="64" rx="6" fill="${color}" mask="url(#${id})"/></svg>`;
}

function resolveImage(src) {
  if (!src) return null;
  const p = path.isAbsolute(src) ? src : path.join(ROOT, src);
  return fs.existsSync(p) ? 'file://' + p : null;
}

// Image slot: the file if it exists, otherwise a labelled placeholder.
function slot(src, label, { filter = '', kind = 'image', position = 'center' } = {}) {
  const url = resolveImage(src);
  if (url) return `<img src="${url}" style="width:100%;height:100%;object-fit:cover;object-position:${position};display:block;filter:${filter}">`;
  const silhouette = kind === 'face'
    ? `<svg viewBox="0 0 200 220" style="position:absolute;left:50%;bottom:0;transform:translateX(-50%);height:88%;opacity:.55;filter:${filter}">
<circle cx="100" cy="70" r="48" fill="#5b616b"/><path d="M10 220 C10 150 50 125 100 125 C150 125 190 150 190 220 Z" fill="#5b616b"/></svg>` : '';
  return `<div style="position:relative;width:100%;height:100%;background:repeating-linear-gradient(45deg,#262b33 0 18px,#2d333c 18px 36px);outline:3px dashed rgba(255,255,255,.35);outline-offset:-10px;display:flex;align-items:flex-start;justify-content:center;overflow:hidden">
${silhouette}<div class="mono" style="position:relative;margin-top:96px;font-size:20px;color:#cfd3d8;background:rgba(10,10,10,.75);padding:6px 12px;text-align:center;max-width:90%">IMAGE SLOT<br>${esc(src || label || '')}</div></div>`;
}

// Thick red arrow. (x,y) = tail; angle in degrees; len in px.
function arrow({ x, y, len = 260, angle = 0, color = C.red, scale = 1 }) {
  const L = len, t = 34 * scale, hw = 64 * scale, hl = 90 * scale;
  return `<svg class="abs top" width="${L + 20}" height="${hw * 2 + 20}" style="left:${x}px;top:${y - hw - 10}px;transform:rotate(${angle}deg);transform-origin:0 ${hw + 10}px;overflow:visible;filter:drop-shadow(0 6px 10px rgba(0,0,0,.5))">
<polygon points="0,${hw + 10 - t / 2} ${L - hl},${hw + 10 - t / 2} ${L - hl},10 ${L},${hw + 10} ${L - hl},${hw * 2 + 10} ${L - hl},${hw + 10 + t / 2} 0,${hw + 10 + t / 2}"
 fill="${color}" stroke="${C.black}" stroke-width="${6 * scale}" stroke-linejoin="round"/></svg>`;
}

function ring({ x, y, r = 120, width = 14, color = C.red }) {
  return `<div class="abs top" style="left:${x - r}px;top:${y - r}px;width:${r * 2}px;height:${r * 2}px;border-radius:50%;border:${width}px solid ${color};box-shadow:0 0 0 5px rgba(0,0,0,.45),inset 0 0 0 5px rgba(0,0,0,.45)"></div>`;
}

// Thumbnail headline box. style: 'black' (white on black) or 'yellow' (black on yellow).
function textBox(text, { size = 140, style = 'black', accent = 'yellow', maxWidth = 1180 } = {}) {
  const bg = style === 'yellow' ? C.yellow : C.black;
  const fg = style === 'yellow' ? C.black : C.white;
  const acc = style === 'yellow' ? 'red' : accent;
  return `<div class="anton" data-fit-w="${maxWidth}" style="display:inline-block;white-space:nowrap;font-size:${size}px;color:${fg};background:${bg};padding:${size * 0.06}px ${size * 0.16}px ${size * 0.02}px;box-shadow:0 10px 30px rgba(0,0,0,.55)">${rich(text, acc)}</div>`;
}

module.exports = { ROOT, C, baseCss, esc, rich, mark, slot, arrow, ring, textBox };
