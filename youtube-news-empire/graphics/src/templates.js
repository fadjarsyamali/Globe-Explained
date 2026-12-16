// Every reusable Red Ticker graphic. Each template returns {w, h, transparent, css, html}.
// Props are documented next to each template; see ../README.md for the job-file format.
const { C, esc, rich, mark, slot, arrow, ring, textBox } = require('./brand');

const KIND = {
  fact: { color: C.cyan, tag: 'FACT', tagText: C.black, accent: 'cyan' },
  whatif: { color: C.yellow, tag: 'WHAT IF…', tagText: C.black, accent: 'yellow' },
  take: { color: C.red, tag: 'OUR TAKE', tagText: C.white, accent: 'red' },
  steelman: { color: C.smoke, tag: 'THE OTHER SIDE', tagText: C.black, accent: 'yellow' },
  example: { color: C.cyan, tag: 'EXAMPLE', tagText: C.black, accent: 'cyan' },
};

const verifyStamp = (on) => on
  ? `<div class="abs mono" style="top:24px;right:24px;background:#ff2bd6;color:#000;font-weight:700;font-size:22px;padding:6px 12px;transform:rotate(2deg)">VERIFY BEFORE USE</div>`
  : '';

const tickerBar = (h = 14) => `<div class="abs" style="left:0;right:0;bottom:0;height:${h}px;background:var(--red)"></div>`;

// ---------- built-in thumbnail props (drawn, so no stock image needed) ----------

function docComponent({ title = 'DOCUMENT', subtitle = '', rows = [], width = 700, rotate = -4, x = 0, y = 0, scale = 1 }) {
  const rowHtml = rows.map((r) => {
    const [label, value, hi] = r;
    return `<div style="display:flex;justify-content:space-between;gap:24px;padding:14px 18px;border-bottom:2px solid #d9d4c7;${hi ? 'background:linear-gradient(transparent 8%,#FFD400 8%,#FFD400 92%,transparent 92%);' : ''}">
<span style="font:800 30px Inter;color:#22262c">${esc(label)}</span><span class="mono" style="font-weight:700;font-size:34px;color:${hi ? '#000' : '#22262c'}">${esc(value)}</span></div>`;
  }).join('');
  return `<div class="abs" style="left:${x}px;top:${y}px;width:${width}px;transform:rotate(${rotate}deg) scale(${scale});transform-origin:top left;background:#f6f3ea;box-shadow:0 30px 60px rgba(0,0,0,.6);padding:30px 26px 34px">
<div style="font:900 34px Inter;color:#111;letter-spacing:.04em">${esc(title)}</div>
<div class="mono" style="font-size:18px;color:#6b6f76;margin:6px 0 18px">${esc(subtitle)}</div>
${rowHtml}
<div style="margin-top:26px;height:10px;width:60%;background:#d9d4c7"></div><div style="margin-top:12px;height:10px;width:40%;background:#d9d4c7"></div></div>`;
}

function certificates({ x = 0, y = 0, scale = 1 }) {
  const cert = (dx, dy, rot) => `<div class="abs" style="left:${dx}px;top:${dy}px;width:440px;height:290px;transform:rotate(${rot}deg);background:#efe6cc;border:10px double #8a6d2a;box-shadow:0 18px 40px rgba(0,0,0,.55);padding:26px;text-align:center">
<div style="font:900 30px Inter;color:#5a4614;letter-spacing:.12em">SHARE CERTIFICATE</div>
<div class="mono" style="font-size:20px;color:#7a6630;margin-top:10px">10,000,000 SHARES</div>
<div style="margin:22px auto 0;width:110px;height:110px;border-radius:50%;border:6px solid #b08a33"></div></div>`;
  const lock = `<svg class="abs" viewBox="0 0 120 140" style="left:300px;top:200px;width:210px;filter:drop-shadow(0 12px 18px rgba(0,0,0,.6))">
<path d="M30 62 V42 a30 30 0 0 1 60 0 V62" fill="none" stroke="#0A0A0A" stroke-width="22"/>
<path d="M30 62 V42 a30 30 0 0 1 60 0 V62" fill="none" stroke="#E10600" stroke-width="12"/>
<rect x="10" y="60" width="100" height="76" rx="10" fill="#E10600" stroke="#0A0A0A" stroke-width="6"/>
<circle cx="60" cy="92" r="11" fill="#0A0A0A"/><rect x="55" y="96" width="10" height="24" fill="#0A0A0A"/></svg>`;
  return `<div class="abs" style="left:${x}px;top:${y}px;width:560px;height:460px;transform:scale(${scale});transform-origin:top left">
${cert(40, 80, -9)}${cert(80, 50, 4)}${cert(60, 100, -2)}${lock}</div>`;
}

const ICONS = {
  bag: `<path d="M38 52 h84 l-8 88 h-68 z" fill="#fff"/><path d="M58 56 V42 a22 22 0 0 1 44 0 V56" fill="none" stroke="#fff" stroke-width="9"/>`,
  bank: `<path d="M80 18 L140 50 H20 Z" fill="#fff"/><rect x="30" y="56" width="14" height="60" fill="#fff"/><rect x="58" y="56" width="14" height="60" fill="#fff"/><rect x="88" y="56" width="14" height="60" fill="#fff"/><rect x="116" y="56" width="14" height="60" fill="#fff"/><rect x="20" y="120" width="120" height="16" fill="#fff"/>`,
  grave: `<path d="M44 140 V66 a36 36 0 0 1 72 0 V140 Z" fill="#fff"/><rect x="28" y="136" width="104" height="10" fill="#fff"/><text x="80" y="100" text-anchor="middle" font-family="Anton" font-size="26" fill="#0A0A0A">R.I.P.</text>`,
  chip: `<rect x="40" y="40" width="80" height="80" rx="8" fill="#fff"/><rect x="58" y="58" width="44" height="44" fill="#0A0A0A"/>${[50, 70, 90, 110].map((v) => `<rect x="${v - 4}" y="22" width="8" height="18" fill="#fff"/><rect x="${v - 4}" y="120" width="8" height="18" fill="#fff"/><rect x="22" y="${v - 4}" width="18" height="8" fill="#fff"/><rect x="120" y="${v - 4}" width="18" height="8" fill="#fff"/>`).join('')}`,
  phone: `<rect x="50" y="18" width="60" height="124" rx="12" fill="#fff"/><rect x="58" y="32" width="44" height="88" fill="#0A0A0A"/>`,
  person: `<circle cx="80" cy="52" r="28" fill="#fff"/><path d="M30 142 C30 100 52 88 80 88 C108 88 130 100 130 142 Z" fill="#fff"/>`,
  briefcase: `<rect x="22" y="56" width="116" height="80" rx="10" fill="#fff"/><path d="M58 56 V40 h44 V56" fill="none" stroke="#fff" stroke-width="10"/><rect x="22" y="86" width="116" height="8" fill="#0A0A0A"/>`,
  crown: `<path d="M24 124 L32 52 L60 84 L80 40 L100 84 L128 52 L136 124 Z" fill="#fff"/><rect x="24" y="128" width="112" height="12" fill="#fff"/>`,
  robot: `<rect x="34" y="50" width="92" height="76" rx="14" fill="#fff"/><circle cx="62" cy="84" r="10" fill="#0A0A0A"/><circle cx="98" cy="84" r="10" fill="#0A0A0A"/><rect x="60" y="106" width="40" height="7" fill="#0A0A0A"/><rect x="76" y="24" width="8" height="26" fill="#fff"/><circle cx="80" cy="22" r="9" fill="#fff"/>`,
  dollar: `<text x="80" y="128" text-anchor="middle" font-family="Anton" font-size="120" fill="#fff">$</text>`,
};
const icon = (name, size = 160) => `<svg viewBox="0 0 160 160" width="${size}" height="${size}">${ICONS[name] || ICONS.dollar}</svg>`;

// ================================ BRAND ================================

const templates = {};

// Logo mark alone on transparent. props: {color}
templates['logo-mark'] = (p) => ({ w: 1200, h: 800, transparent: true, css: '', html: `<div class="abs" style="inset:0;display:flex;align-items:center;justify-content:center">${mark(1100, p.color)}</div>` });

// Avatar 800×800 (YouTube crops it to a circle).
templates.avatar = () => ({
  w: 800, h: 800, css: '',
  html: `<div class="abs" style="inset:0;background:radial-gradient(circle at 50% 45%,#2a0b0b 0%,#0A0A0A 62%)"></div>
<div class="abs" style="inset:0;display:flex;align-items:center;justify-content:center">${mark(520)}</div>`,
});

// Wordmark: mark + RED TICKER. props: {color: text colour}
templates.wordmark = (p) => ({
  w: 1600, h: 360, transparent: true, css: '',
  html: `<div class="abs" style="inset:0;display:flex;align-items:center;gap:44px;padding-left:40px">${mark(300)}
<div class="anton" style="font-size:230px;color:${p.color || C.white};line-height:1">RED TICKE<span class="acc-red">R</span></div></div>`,
});

// YouTube branding watermark 150×150 (transparent).
templates.watermark = () => ({ w: 150, h: 150, transparent: true, css: '', html: `<div class="abs" style="inset:0;display:flex;align-items:center;justify-content:center">${mark(138)}</div>` });

// Channel banner 2560×1440. props: {tagline, schedule, ticker, guides}
templates.banner = (p) => {
  const ticker = (p.ticker || 'BILLIONAIRES ■ BIG TECH ■ AI ■ THE FINE PRINT ■ THE RECEIPTS ■ ').repeat(6);
  const rows = Array.from({ length: 9 }, (_, i) => `<div class="anton" style="position:absolute;left:${-200 - (i % 3) * 300}px;top:${80 + i * 150}px;white-space:nowrap;font-size:96px;color:rgba(255,255,255,${i % 2 ? 0.02 : 0.035})">${esc(ticker)}</div>`).join('');
  const guides = p.guides ? `<div class="abs" style="left:507px;top:508px;width:1546px;height:423px;outline:4px dashed #ff2bd6"></div>
<div class="abs mono" style="left:507px;top:470px;color:#ff2bd6;font-size:26px">SAFE AREA 1546×423 (visible on all devices)</div>
<div class="abs" style="left:0;top:0;right:0;bottom:0;outline:4px dashed #00ff88;outline-offset:-4px"></div>
<div class="abs mono" style="left:20px;top:16px;color:#00ff88;font-size:26px">TV ONLY 2560×1440</div>
<div class="abs" style="left:0;top:508px;width:2560px;height:423px;outline:4px dashed #ffb800"></div>
<div class="abs mono" style="left:20px;top:940px;color:#ffb800;font-size:26px">DESKTOP MAX WIDTH 2560×423</div>` : '';
  return {
    w: 2560, h: 1440, css: '',
    html: `<div class="abs grid-bg" style="inset:0;background-color:#0A0A0A"></div>
<div class="abs" style="inset:0;background:radial-gradient(ellipse at 40% 50%,rgba(225,6,0,.22),transparent 60%)"></div>
${rows}
<div class="abs" style="left:507px;top:508px;width:1546px;height:423px;display:flex;flex-direction:column;justify-content:center;padding-left:30px">
<div style="display:flex;align-items:center;gap:40px">${mark(230)}<div class="anton" style="font-size:190px;line-height:1">RED TICKE<span class="acc-red">R</span></div></div>
<div style="font:500 50px Inter;color:#e8eaed;margin-top:16px">${esc(p.tagline || 'The headline is just the beginning.')}</div>
<div style="height:12px;width:1050px;background:var(--red);margin-top:26px"></div>
<div class="mono" style="font-size:36px;margin-top:20px;color:#fff">${esc(p.schedule || 'NEW VIDEOS: MON · WED · FRI   |   DAILY SHORTS')}</div></div>
${guides}`,
  };
};

// ============================ VIDEO OVERLAYS (1920×1080) ============================

// FACT / WHAT IF / OUR TAKE / THE OTHER SIDE card. props: {kind, text, source, tag, verify, position: 'center'|'lower'}
templates.card = (p) => {
  const k = KIND[p.kind || 'fact'];
  const top = p.position === 'lower' ? 'auto' : '50%';
  return {
    w: 1920, h: 1080, transparent: true, css: '',
    html: `<div class="abs" style="left:50%;top:${top};bottom:${p.position === 'lower' ? '110px' : 'auto'};transform:translate(-50%,${p.position === 'lower' ? '0' : '-50%'});width:1500px">
<div style="display:inline-block;background:${k.color};color:${k.tagText};font:900 34px Inter;letter-spacing:.08em;padding:10px 22px">${esc(p.tag || k.tag)}</div>
<div style="background:rgba(10,10,10,.93);border-left:12px solid ${k.color};padding:44px 60px 40px;box-shadow:0 20px 60px rgba(0,0,0,.5)">
<div style="font:800 ${p.size || 64}px/1.15 Inter;color:#fff">${rich(p.text, k.accent)}</div>
${p.source ? `<div class="mono" style="font-size:26px;color:var(--smoke);margin-top:26px">SOURCE: ${esc(p.source)}</div>` : ''}
</div></div>${verifyStamp(p.verify)}`,
  };
};

// Worked-example / data card. props: {tag, title, rows:[[label,value,highlight?]], note, verify}
templates['data-card'] = (p) => {
  const k = KIND[p.kind || 'example'];
  const rows = (p.rows || []).map(([l, v, hi]) => `<div style="display:flex;justify-content:space-between;align-items:baseline;padding:18px 0;border-bottom:2px dashed rgba(255,255,255,.15)">
<span class="mono" style="font-size:36px;color:#cfd3d8">${esc(l)}</span><span class="mono" style="font-weight:700;font-size:48px;white-space:nowrap;color:${hi ? C.yellow : '#fff'}">${esc(v)}</span></div>`).join('');
  return {
    w: 1920, h: 1080, transparent: true, css: '',
    html: `<div class="abs" style="left:50%;top:50%;transform:translate(-50%,-50%);width:1300px">
<div style="display:inline-block;background:${k.color};color:${k.tagText};font:900 34px Inter;letter-spacing:.08em;padding:10px 22px">${esc(p.tag || k.tag)}</div>
<div style="background:rgba(30,35,41,.96);border-left:12px solid ${k.color};padding:40px 60px 36px;box-shadow:0 20px 60px rgba(0,0,0,.5)">
${p.title ? `<div style="font:800 48px Inter;margin-bottom:14px">${rich(p.title, k.accent)}</div>` : ''}${rows}
${p.note ? `<div class="mono" style="font-size:24px;color:var(--smoke);margin-top:22px">${esc(p.note)}</div>` : ''}</div></div>${verifyStamp(p.verify)}`,
  };
};

// Name/title lower-third. props: {name, title}
templates['lower-third'] = (p) => ({
  w: 1920, h: 1080, transparent: true, css: '',
  html: `<div class="abs" style="left:110px;bottom:120px;display:flex;box-shadow:0 14px 40px rgba(0,0,0,.5)">
<div style="width:12px;background:var(--red)"></div>
<div style="background:rgba(30,35,41,.96);padding:22px 44px 24px 30px">
<div style="font:800 54px Inter;line-height:1.1">${esc(p.name || 'NAME SURNAME')}</div>
<div style="font:500 32px Inter;color:var(--smoke);margin-top:6px">${esc(p.title || 'Title, Organisation')}</div></div></div>`,
});

// Small source tag, bottom-left. props: {source, date}
templates['source-tag'] = (p) => ({
  w: 1920, h: 1080, transparent: true, css: '',
  html: `<div class="abs mono" style="left:110px;bottom:70px;background:rgba(10,10,10,.85);padding:12px 20px;font-size:28px;color:#e8eaed;border-left:6px solid var(--cyan)">
<span style="color:var(--cyan);font-weight:700">SOURCE</span>&nbsp; ${esc(p.source || 'Outlet, "Headline"')}${p.date ? ` · ${esc(p.date)}` : ''}</div>`,
});

// Big text pop. props: {text, size, style: 'black'|'yellow'}
templates['text-pop'] = (p) => ({
  w: 1920, h: 1080, transparent: true, css: '',
  html: `<div class="abs" style="inset:0;display:flex;align-items:center;justify-content:center;text-align:center">${textBox(p.text, { size: p.size || 150, style: p.style })}</div>`,
});

// Full-screen step / chapter card. props: {number, label, sub}
templates['step-card'] = (p) => ({
  w: 1920, h: 1080, css: '',
  html: `<div class="abs grid-bg vignette" style="inset:0;background-color:#0A0A0A"></div>
<div class="abs" style="inset:0;display:flex;align-items:center;justify-content:center;gap:70px">
<div class="anton" style="font-size:720px;color:var(--red);line-height:.8;text-shadow:0 20px 60px rgba(225,6,0,.35)">${esc(p.number || '1')}</div>
<div><div class="mono" style="font-size:40px;color:var(--smoke);letter-spacing:.2em">${esc(p.kicker || 'STEP ' + (p.number || '1'))}</div>
<div class="anton" style="font-size:320px;line-height:.9">${rich(p.label || 'BUY')}</div>
${p.sub ? `<div style="font:500 46px Inter;color:#cfd3d8;margin-top:18px;max-width:900px">${rich(p.sub)}</div>` : ''}</div></div>
${tickerBar(16)}`,
});

// Two-scenario fork. props: {question, a, b, labelA, labelB}
templates['scenario-split'] = (p) => {
  const side = (label, text, color, fg) => `<div style="flex:1;padding:120px 90px 0;position:relative">
<div style="display:inline-block;background:${color};color:${fg};font:900 40px Inter;letter-spacing:.08em;padding:12px 24px">${esc(label)}</div>
<div style="font:800 62px/1.18 Inter;margin-top:40px">${rich(text)}</div></div>`;
  return {
    w: 1920, h: 1080, css: '',
    html: `<div class="abs grid-bg" style="inset:0;background-color:#0A0A0A"></div>
<div class="abs" style="left:0;top:0;width:960px;height:1080px;background:linear-gradient(180deg,rgba(0,212,255,.10),transparent 60%)"></div>
<div class="abs" style="left:960px;top:0;width:960px;height:1080px;background:linear-gradient(180deg,rgba(225,6,0,.16),transparent 60%)"></div>
<div class="abs" style="inset:0;display:flex">${side(p.labelA || 'SCENARIO A', p.a, C.cyan, C.black)}${side(p.labelB || 'SCENARIO B', p.b, C.red, C.white)}</div>
<svg class="abs" style="left:925px;top:0" width="70" height="1080"><polyline points="35,0 55,200 15,380 55,560 15,740 55,920 35,1080" fill="none" stroke="#fff" stroke-width="8"/></svg>
${p.question ? `<div class="abs" style="left:0;right:0;bottom:70px;text-align:center;font:800 46px Inter;color:#cfd3d8">${rich(p.question)}</div>` : ''}
${tickerBar()}`,
  };
};

// YOU DECIDE A/B outro card. props: {a, aSub, b, bSub, title}
templates['you-decide'] = (p) => {
  const half = (letter, head, sub, color) => `<div style="flex:1;display:flex;flex-direction:column;align-items:center;text-align:center;padding:0 60px">
<div class="anton" style="font-size:420px;line-height:.85;color:${color}">${letter}</div>
<div class="anton" style="font-size:96px;margin-top:20px">${esc(head)}</div>
<div style="font:500 38px/1.3 Inter;color:#cfd3d8;margin-top:18px;max-width:700px">${esc(sub || '')}</div></div>`;
  return {
    w: 1920, h: 1080, css: '',
    html: `<div class="abs grid-bg" style="inset:0;background-color:#0A0A0A"></div>
<div class="abs anton" style="left:0;right:0;top:60px;text-align:center;font-size:110px">${rich(p.title || 'YOU *DECIDE*')}</div>
<div class="abs" style="left:0;right:0;top:250px;display:flex">${half('A', p.a, p.aSub, C.yellow)}${half('B', p.b, p.bSub, C.red)}</div>
<div class="abs" style="left:958px;top:280px;width:4px;height:640px;background:rgba(255,255,255,.2)"></div>
<div class="abs mono" style="left:0;right:0;bottom:50px;text-align:center;font-size:30px;color:var(--smoke)">COMMENT A OR B · BEST ARGUMENT FROM EACH SIDE GETS PINNED</div>${tickerBar()}`,
  };
};

// Breaking ticker crawl bar (pan it horizontally in the editor). props: {label, items[]}
templates['ticker-crawl'] = (p) => {
  const items = (p.items || ['Headline one', 'Headline two', 'Headline three']).map((t) => `<span style="margin:0 34px">${esc(t)}</span><span style="color:var(--red)">■</span>`).join('');
  return {
    w: 3840, h: 1080, transparent: true, css: '',
    html: `<div class="abs" style="left:0;right:0;bottom:60px;height:84px;display:flex;align-items:stretch;box-shadow:0 10px 30px rgba(0,0,0,.5)">
<div class="anton" style="background:var(--red);font-size:56px;padding:12px 34px 0;white-space:nowrap">${esc(p.label || 'RED TICKER')}</div>
<div style="flex:1;background:rgba(10,10,10,.94);display:flex;align-items:center;white-space:nowrap;font:800 40px Inter;overflow:hidden">${items}${items}</div></div>`,
  };
};

// End screen background. props: {heading, guides}
templates['end-screen'] = (p) => {
  const guides = p.guides ? `<div class="abs" style="left:150px;top:300px;width:960px;height:540px;outline:4px dashed #ff2bd6;display:flex;align-items:center;justify-content:center"><span class="mono" style="color:#ff2bd6;font-size:30px">VIDEO ELEMENT (best for viewer / next episode)</span></div>
<div class="abs" style="left:1290px;top:370px;width:400px;height:400px;border-radius:50%;outline:4px dashed #ff2bd6;display:flex;align-items:center;justify-content:center"><span class="mono" style="color:#ff2bd6;font-size:28px">SUBSCRIBE</span></div>` : '';
  return {
    w: 1920, h: 1080, css: '',
    html: `<div class="abs grid-bg vignette" style="inset:0;background-color:#0A0A0A"></div>
<div class="abs" style="inset:0;background:radial-gradient(ellipse at 70% 55%,rgba(225,6,0,.18),transparent 55%)"></div>
<div class="abs" style="left:150px;top:120px;display:flex;align-items:center;gap:30px">${mark(130)}<div class="anton" style="font-size:110px">${rich(p.heading || 'WATCH *NEXT*', 'red')}</div></div>
<div class="abs" style="left:150px;top:300px;width:960px;height:540px;border:6px solid rgba(255,255,255,.12);background:rgba(255,255,255,.03)"></div>
<div class="abs" style="left:1270px;top:350px;width:440px;height:440px;border-radius:50%;border:6px solid rgba(225,6,0,.6)"></div>
<div class="abs anton" style="left:1290px;top:820px;width:400px;text-align:center;font-size:64px">SUBSCRIBE</div>
<div class="abs" style="left:150px;bottom:110px;font:500 40px Inter;color:#cfd3d8">The headline is just the beginning.</div>
${guides}${tickerBar(16)}`,
  };
};

// ================================ SHORTS (1080×1920) ================================

// First frame / hook card. props: {hook, kicker}
templates['shorts-hook'] = (p) => ({
  w: 1080, h: 1920, css: '',
  html: `<div class="abs grid-bg vignette" style="inset:0;background-color:#0A0A0A"></div>
<div class="abs" style="inset:0;background:radial-gradient(ellipse at 50% 40%,rgba(225,6,0,.25),transparent 60%)"></div>
<div class="abs" style="left:0;right:0;top:160px;height:16px;background:var(--red)"></div>
<div class="abs" style="left:70px;top:220px;display:flex;align-items:center;gap:20px">${mark(110)}<span class="anton" style="font-size:60px">RED TICKER</span></div>
<div class="abs" data-fit style="left:70px;width:860px;top:400px;height:1000px;display:flex;align-items:center;font:900 170px/1.02 Montserrat;text-transform:uppercase"><div>${rich(p.hook || 'HOOK TEXT *HERE*')}</div></div>
${p.kicker ? `<div class="abs mono" style="left:70px;top:1440px;font-size:38px;color:var(--smoke)">${esc(p.kicker)}</div>` : ''}`,
});

// A/B debate card for Shorts. props: {question, a, b}
templates['shorts-ab'] = (p) => {
  const block = (letter, text, color) => `<div style="flex:1;display:flex;align-items:center;gap:40px;padding:0 70px">
<div class="anton" style="font-size:420px;line-height:.85;color:${color}">${letter}</div>
<div class="anton" data-fit-w="560" style="display:inline-block;font-size:170px;line-height:1;white-space:nowrap">${esc(text)}</div></div>`;
  return {
    w: 1080, h: 1920, css: '',
    html: `<div class="abs grid-bg" style="inset:0;background-color:#0A0A0A"></div>
<div class="abs" data-fit style="left:70px;width:860px;top:200px;height:340px;display:flex;align-items:flex-end;font:900 110px/1.05 Montserrat;text-transform:uppercase"><div>${rich(p.question || 'QUESTION?')}</div></div>
<div class="abs" style="left:0;right:0;top:580px;height:960px;display:flex;flex-direction:column">${block('A', p.a || 'OPTION', C.yellow)}
<div style="height:4px;margin:0 70px;background:rgba(255,255,255,.2)"></div>${block('B', p.b || 'OPTION', C.red)}</div>`,
  };
};

// Caption style reference (transparent). props: {lines[]}
templates['shorts-caption'] = (p) => ({
  w: 1080, h: 1920, transparent: true,
  css: `.cap{font:900 96px/1.08 Montserrat;text-transform:uppercase;color:#fff;-webkit-text-stroke:16px #0A0A0A;paint-order:stroke fill;text-align:center}`,
  html: `<div class="abs cap" style="left:60px;right:160px;top:760px">${(p.lines || ['THEY SAID', '*AI.*']).map((l) => rich(l)).join('<br>')}</div>`,
});

// Safe-zone guide for Shorts (approximate; check in the YouTube app).
templates['shorts-safezone'] = () => ({
  w: 1080, h: 1920, transparent: true, css: '',
  html: `<div class="abs" style="left:0;right:0;top:0;height:140px;background:rgba(255,43,214,.35)"></div>
<div class="abs" style="right:0;top:780px;width:150px;height:760px;background:rgba(255,43,214,.35)"></div>
<div class="abs" style="left:0;right:0;bottom:0;height:380px;background:rgba(255,43,214,.35)"></div>
<div class="abs" style="left:60px;right:160px;top:180px;bottom:400px;outline:4px dashed #00ff88"></div>
<div class="abs mono" style="left:70px;top:190px;color:#00ff88;font-size:30px;background:#000;padding:4px 10px">SAFE FOR TEXT (approx.)</div>
<div class="abs mono" style="left:20px;bottom:300px;color:#fff;font-size:28px;background:#000;padding:4px 10px">TITLE / CHANNEL / CAPTION UI</div>
<div class="abs mono" style="right:10px;top:1150px;color:#fff;font-size:24px;background:#000;padding:4px 8px;writing-mode:vertical-rl">BUTTONS</div>`,
});

// ================================ THUMBNAILS (1280×720) ================================

const seriesTag = (s) => s ? `<div class="abs top" style="left:0;top:28px;background:var(--red);font:900 24px Inter;letter-spacing:.1em;padding:8px 18px 8px 24px">${esc(s)}</div>` : '';
const thumb = (html, bg = '#0A0A0A') => ({ w: 1280, h: 720, css: '', html: `<div class="abs" style="inset:0;background:${bg}"></div>${html}<div class="abs vignette" style="inset:0"></div><div class="abs" style="left:0;top:0;bottom:0;width:12px;background:var(--red)"></div>` });

function rightSide(p) {
  if (p.builtin === 'certificates') return certificates({ x: 670, y: 120, scale: 1.05 });
  if (p.builtin === 'doc') return docComponent({ x: 690, y: 90, width: 560, ...p.doc });
  return `<div class="abs" style="left:640px;top:0;width:640px;height:720px">${slot(p.object, 'object / product / logo')}</div>`;
}

// Layout 1: Reaction Split. props: {face, object | builtin:'certificates'|'doc', doc, circle:{x,y,r}, text, textStyle, series}
templates['thumb-split'] = (p) => thumb(`
<div class="abs" style="left:0;top:0;width:640px;height:720px;background:radial-gradient(circle at 45% 40%,#4a0d0b,#0A0A0A 70%)"></div>
<div class="abs" style="left:640px;top:0;width:640px;height:720px;background:radial-gradient(circle at 50% 50%,#2c333d,#14181d 75%)"></div>
<div class="abs" style="left:0;top:0;width:640px;height:720px">${slot(p.face, 'face cutout (sceptical / shocked)', { kind: 'face' })}</div>
${rightSide(p)}
${p.circle ? ring(p.circle) : ''}
<div class="abs top" style="left:40px;bottom:46px">${textBox(p.text || 'WAIT… *WHAT?*', { size: p.size || 120, style: p.textStyle })}</div>
${seriesTag(p.series)}`);

// Layout 2: Then vs Now. props: {then, now, thenYear, nowYear, quote, text, series}
templates['thumb-then-now'] = (p) => thumb(`
<div class="abs" style="left:0;top:0;width:640px;height:720px">${slot(p.then, 'THEN photo (auto greyscale)', { kind: 'face', filter: 'grayscale(1) contrast(1.1)' })}</div>
<div class="abs" style="left:640px;top:0;width:640px;height:720px">${slot(p.now, 'NOW photo (full colour)', { kind: 'face' })}</div>
<div class="abs top anton" style="left:40px;top:90px;font-size:80px;background:#0A0A0A;padding:6px 18px 0;color:#cfd3d8">${esc(p.thenYear || '2019')}</div>
<div class="abs top anton" style="right:40px;top:90px;font-size:80px;background:var(--red);padding:6px 18px 0">${esc(p.nowYear || '2026')}</div>
${arrow({ x: 520, y: 360, len: 260, angle: 0 })}
<div class="abs top" style="left:40px;bottom:50px;max-width:560px"><div class="anton" style="font-size:92px;background:#0A0A0A;padding:8px 20px 2px;display:inline;line-height:1.15;text-decoration:line-through;text-decoration-color:var(--red);text-decoration-thickness:12px">“${esc(p.quote || "I'D NEVER")}”</div></div>
${p.text ? `<div class="abs top" style="left:700px;bottom:110px">${textBox(p.text, { size: 96 })}</div>` : ''}
${seriesTag(p.series)}`);

// Layout 3: Big Map / Big Object. props: {hot:{x,y}, inset, text, series, icon}
templates['thumb-map'] = (p) => {
  const hx = p.hot?.x ?? 520, hy = p.hot?.y ?? 330;
  return thumb(`
<svg class="abs" style="left:110px;top:40px" width="640" height="640" viewBox="0 0 640 640">
<defs><pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="8" cy="8" r="3" fill="#3b4450"/></pattern>
<clipPath id="globe"><circle cx="320" cy="320" r="300"/></clipPath></defs>
<circle cx="320" cy="320" r="300" fill="#12161b"/><rect width="640" height="640" fill="url(#dots)" clip-path="url(#globe)"/>
${[0, 60, 120, 180, 240].map((r) => `<ellipse cx="320" cy="320" rx="${Math.abs(300 - r)}" ry="300" fill="none" stroke="#2a313a" stroke-width="2"/>`).join('')}
${[-200, -100, 0, 100, 200].map((dy) => `<ellipse cx="320" cy="${320 + dy}" rx="${Math.sqrt(300 * 300 - dy * dy)}" ry="18" fill="none" stroke="#2a313a" stroke-width="2"/>`).join('')}
<circle cx="320" cy="320" r="300" fill="none" stroke="#3b4450" stroke-width="3"/></svg>
<div class="abs" style="left:${hx - 150}px;top:${hy - 150}px;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,rgba(225,6,0,.95) 0 18%,rgba(225,6,0,.45) 35%,transparent 70%)"></div>
${[70, 120, 170].map((r, i) => `<div class="abs" style="left:${hx - r}px;top:${hy - r}px;width:${r * 2}px;height:${r * 2}px;border-radius:50%;border:${6 - i * 1.5}px solid rgba(225,6,0,${0.9 - i * 0.25})"></div>`).join('')}
${p.icon ? `<div class="abs" style="left:${hx - 55}px;top:${hy - 55}px">${icon(p.icon, 110)}</div>` : ''}
<div class="abs" style="right:40px;top:40px;width:250px;height:250px;border:8px solid var(--red);box-shadow:0 10px 30px rgba(0,0,0,.6)">${slot(p.inset, 'leader / logo inset', { kind: 'face' })}</div>
<div class="abs top" style="right:60px;top:370px;text-align:right">${textBox(p.text || '⚠ *NEXT?*', { size: p.size || 150 })}</div>
${seriesTag(p.series)}`, 'radial-gradient(ellipse at 35% 50%,#1b2027,#0A0A0A 70%)');
};

// Layout 4: Arrow & Detail. props: {doc:{title,subtitle,rows,rotate}, arrow:{x,y,len,angle}, circle, text, textStyle, series, image}
templates['thumb-detail'] = (p) => thumb(`
<div class="abs grid-bg" style="inset:0;background-color:#1E2329"></div>
${p.image ? `<div class="abs" style="left:60px;top:60px;width:720px;height:600px;transform:rotate(-3deg);box-shadow:0 30px 60px rgba(0,0,0,.6)">${slot(p.image, 'document screenshot')}</div>`
    : docComponent({ x: 70, y: 110, width: 720, rotate: -4, ...(p.doc || {}) })}
${arrow(p.arrow || { x: 1180, y: 520, len: 330, angle: 180 })}
${p.circle ? ring(p.circle) : ''}
<div class="abs top" style="right:40px;top:60px;text-align:right">${textBox(p.text || '*PAGE 47*', { size: p.size || 130, style: p.textStyle })}</div>
${seriesTag(p.series)}`);

// Steps row (icons). props: {steps:[{icon,label}], highlight (index), text, series}
templates['thumb-steps'] = (p) => {
  const steps = p.steps || [{ icon: 'bag', label: 'BUY' }, { icon: 'bank', label: 'BORROW' }, { icon: 'grave', label: 'DIE' }];
  const hi = p.highlight ?? steps.length - 1;
  const cols = steps.map((s, i) => `<div style="width:300px;display:flex;flex-direction:column;align-items:center;position:relative">
<div style="width:230px;height:230px;border-radius:50%;background:${i === hi ? '#2a0b0b' : '#1E2329'};display:flex;align-items:center;justify-content:center;border:6px solid #3b4450">${icon(s.icon, 150)}</div>
<div class="anton" style="font-size:66px;margin-top:22px;white-space:nowrap;color:${i === hi ? C.yellow : '#fff'}">${i + 1}. ${esc(s.label)}</div></div>`).join('');
  return thumb(`
<div class="abs grid-bg" style="inset:0;background-color:#0A0A0A"></div>
<div class="abs" style="left:0;right:0;top:250px;display:flex;justify-content:center;gap:90px">${cols}</div>
${arrow({ x: 390, y: 371, len: 110, angle: 0, scale: 0.55 })}${arrow({ x: 775, y: 371, len: 110, angle: 0, scale: 0.55 })}
${ring({ x: 250 + hi * 390, y: 371, r: 138, width: 14 })}
<div class="abs top" style="left:0;right:0;top:78px;text-align:center">${textBox(p.text || 'STEP 3*?!*', { size: p.size || 130 })}</div>
${seriesTag(p.series)}`);
};

// Layout 5: Versus. props: {a, b, text, series}
templates['thumb-versus'] = (p) => thumb(`
<div class="abs" style="left:0;top:0;width:660px;height:720px">${slot(p.a, 'FACE A (facing right)', { kind: 'face' })}</div>
<div class="abs" style="left:620px;top:0;width:660px;height:720px">${slot(p.b, 'FACE B (facing left)', { kind: 'face' })}</div>
<svg class="abs" style="left:560px;top:0" width="160" height="720" viewBox="0 0 160 720"><polygon points="70,0 110,0 70,200 120,200 50,440 95,440 30,720 60,420 20,420 80,220 40,220" fill="#E10600" stroke="#0A0A0A" stroke-width="6" stroke-linejoin="round"/></svg>
<div class="abs top" style="left:0;right:0;bottom:56px;text-align:center">${textBox(p.text || "WHO'S *LYING?*", { size: p.size || 120 })}</div>
${seriesTag(p.series)}`);

// Red rubber stamp, e.g. TAXED / NOT HIRED.
const stamp = (text, { x, y, rotate = -12, size = 74, color = C.red } = {}) => `<div class="abs top anton" style="left:${x}px;top:${y}px;transform:rotate(${rotate}deg);font-size:${size}px;color:${color};border:8px solid ${color};padding:${size * 0.08}px ${size * 0.2}px 0;background:rgba(10,10,10,.55);white-space:nowrap;box-shadow:0 8px 24px rgba(0,0,0,.5)">${esc(text)}</div>`;

// One side of a faceless comparison: an icon, a drawn document, share certificates or an image.
function compareSide(side = {}, x0) {
  const cx = x0 + 320;
  let body = '';
  if (side.builtin === 'doc') body = docComponent({ x: x0 + 70, y: 190, width: 500, rotate: side.rotate ?? -3, ...(side.doc || {}) });
  else if (side.builtin === 'certificates') body = certificates({ x: x0 + 30, y: 130, scale: 1 });
  else if (side.image) body = `<div class="abs" style="left:${x0}px;top:0;width:640px;height:720px">${slot(side.image, 'image / editorial photo')}</div>`;
  else body = `<div class="abs" style="left:${cx - 160}px;top:200px;filter:drop-shadow(0 16px 30px rgba(0,0,0,.6))">${icon(side.icon || 'person', 320)}</div>`;
  return `${body}
${side.label ? `<div class="abs top anton" style="left:${x0}px;width:640px;top:${side.labelTop ?? 78}px;text-align:center;font-size:${side.labelSize || 84}px;color:${side.labelColor || '#fff'};text-shadow:0 6px 20px rgba(0,0,0,.7)">${rich(side.label)}</div>` : ''}
${side.stamp ? stamp(side.stamp, { x: x0 + (side.stampX ?? 150), y: side.stampY ?? 420, rotate: side.stampRotate ?? -12, color: side.stampColor || C.red }) : ''}
${side.ring ? ring({ x: cx, y: 360, r: 168, width: 14 }) : ''}`;
}

// Faceless comparison (A vs B). props: {left, right, text, textStyle, series, divider: 'vs'|'bolt'}
// side props: {icon | builtin:'doc'|'certificates' | image, doc, label, stamp, stampColor, stampX, stampY, ring}
templates['thumb-compare'] = (p) => thumb(`
<div class="abs" style="left:0;top:0;width:640px;height:720px;background:radial-gradient(circle at 50% 45%,#2c333d,#14181d 75%)"></div>
<div class="abs" style="left:640px;top:0;width:640px;height:720px;background:radial-gradient(circle at 50% 45%,#4a0d0b,#0A0A0A 75%)"></div>
${compareSide(p.left, 0)}${compareSide(p.right, 640)}
${p.divider === 'bolt'
    ? `<svg class="abs top" style="left:560px;top:0" width="160" height="720" viewBox="0 0 160 720"><polygon points="70,0 110,0 70,200 120,200 50,440 95,440 30,720 60,420 20,420 80,220 40,220" fill="#E10600" stroke="#0A0A0A" stroke-width="6" stroke-linejoin="round"/></svg>`
    : `<div class="abs top anton" style="left:575px;top:300px;width:130px;height:130px;border-radius:50%;background:var(--red);border:6px solid #0A0A0A;display:flex;align-items:center;justify-content:center;font-size:70px;padding-top:8px">VS</div>`}
<div class="abs top" style="left:0;right:0;bottom:44px;text-align:center">${textBox(p.text || 'WHO *WINS?*', { size: p.size || 110, style: p.textStyle })}</div>
${seriesTag(p.series)}`);

// Headline card: our own design that names the outlet, instead of a screenshot of its website.
// props: {outlet, headline, date, kicker, rotate}
templates['headline-card'] = (p) => ({
  w: 1920, h: 1080, transparent: true, css: '',
  html: `<div class="abs" style="left:50%;top:50%;width:1300px;transform:translate(-50%,-50%) rotate(${p.rotate ?? -1.5}deg);background:#f6f3ea;box-shadow:0 30px 80px rgba(0,0,0,.6);padding:50px 64px 54px;border-top:14px solid var(--red)">
<div style="display:flex;justify-content:space-between;align-items:baseline"><span class="mono" style="font-weight:700;font-size:30px;color:#22262c;letter-spacing:.08em">${esc((p.outlet || 'OUTLET').toUpperCase())}</span>
<span class="mono" style="font-size:26px;color:#6b6f76">${esc(p.date || '')}</span></div>
${p.kicker ? `<div style="font:800 28px Inter;color:var(--red);margin-top:26px;letter-spacing:.06em">${esc(p.kicker.toUpperCase())}</div>` : ''}
<div style="font:900 ${p.size || 68}px/1.12 Inter;color:#111;margin-top:${p.kicker ? 10 : 28}px">${rich(p.headline || 'Headline goes here', 'red')}</div>
<div style="margin-top:34px;height:10px;width:70%;background:#d9d4c7"></div><div style="margin-top:14px;height:10px;width:52%;background:#d9d4c7"></div></div>
${verifyStamp(p.verify)}`,
});

// Quote card for public statements. props: {quote, who, role, source, verify}
templates['quote-card'] = (p) => ({
  w: 1920, h: 1080, transparent: true, css: '',
  html: `<div class="abs" style="left:50%;top:50%;transform:translate(-50%,-50%);width:1450px;background:rgba(10,10,10,.94);border-left:12px solid var(--cyan);padding:56px 70px 50px 150px;box-shadow:0 20px 60px rgba(0,0,0,.5)">
<div class="anton abs" style="left:40px;top:10px;font-size:220px;color:var(--cyan);line-height:1">“</div>
<div style="font:800 ${p.size || 60}px/1.2 Inter">${rich(p.quote || 'Quote goes here', 'cyan')}</div>
<div style="margin-top:30px;font:800 36px Inter">${esc(p.who || 'Name')}<span style="font-weight:500;color:var(--smoke)">${p.role ? ' · ' + esc(p.role) : ''}</span></div>
${p.source ? `<div class="mono" style="font-size:26px;color:var(--smoke);margin-top:10px">SOURCE: ${esc(p.source)}</div>` : ''}</div>
${verifyStamp(p.verify)}`,
});

// ---------- used by the automatic video editor (make_episode.py) ----------

// Plain branded background (behind transparent cards when there's no B-roll).
templates.bg = (p) => ({
  w: p.w || 1920, h: p.h || 1080, css: '',
  html: `<div class="abs grid-bg" style="inset:0;background-color:#0A0A0A"></div>
<div class="abs" style="inset:0;background:radial-gradient(ellipse at ${p.glow || '30% 40%'},rgba(225,6,0,.22),transparent 60%)"></div>
<div class="abs" style="inset:0;background:radial-gradient(ellipse at 80% 90%,rgba(0,212,255,.06),transparent 50%)"></div>`,
});

// Kinetic text: the sentence being narrated, big, on brand. props: {text, kicker}
templates.kinetic = (p) => ({
  w: 1920, h: 1080, css: '',
  html: `<div class="abs grid-bg vignette" style="inset:0;background-color:#0A0A0A"></div>
<div class="abs" style="inset:0;background:radial-gradient(ellipse at ${p.glow || '25% 45%'},rgba(225,6,0,.20),transparent 60%)"></div>
<div class="abs" style="left:150px;top:110px;display:flex;align-items:center;gap:22px">${mark(70)}<span class="mono" style="font-size:28px;color:var(--smoke);letter-spacing:.14em">${esc((p.kicker || '').toUpperCase())}</span></div>
<div class="abs top" data-fit style="left:150px;width:1560px;top:230px;height:640px;display:flex;align-items:center;font:800 92px/1.16 Inter"><div>${rich(p.text || '')}</div></div>
<div class="abs" style="left:150px;bottom:150px;width:120px;height:10px;background:var(--red)"></div>
<div class="abs" style="left:0;right:0;bottom:0;height:14px;background:var(--red)"></div>`,
});

// Vertical branded background for Shorts.
templates['shorts-bg'] = () => ({
  w: 1080, h: 1920, css: '',
  html: `<div class="abs grid-bg" style="inset:0;background-color:#0A0A0A"></div>
<div class="abs" style="inset:0;background:radial-gradient(ellipse at 50% 35%,rgba(225,6,0,.28),transparent 60%)"></div>
<div class="abs" style="left:0;right:0;top:160px;height:16px;background:var(--red)"></div>
<div class="abs" style="left:70px;top:220px;display:flex;align-items:center;gap:20px">${mark(110)}<span class="anton" style="font-size:60px">RED TICKER</span></div>`,
});

// Static frame laid over moving stock photos: dims the photo, fixed series tag, bottom bar.
// It never moves, so the series tag stays still while the photo zooms underneath. props: {kicker}
templates['photo-frame'] = (p) => ({
  w: 1920, h: 1080, transparent: true, css: '',
  html: `<div class="abs" style="inset:0;background:rgba(0,0,0,.28)"></div>
<div class="abs" style="left:0;right:0;top:0;height:260px;background:linear-gradient(180deg,rgba(0,0,0,.65),transparent)"></div>
<div class="abs" style="left:0;right:0;bottom:0;height:300px;background:linear-gradient(0deg,rgba(0,0,0,.70),transparent)"></div>
<div class="abs" style="left:0;top:0;bottom:0;width:1200px;background:linear-gradient(90deg,rgba(0,0,0,.55),transparent)"></div>
<div class="abs" style="left:70px;top:56px;display:flex;align-items:center;gap:18px">${mark(56)}<span class="mono" style="font-size:24px;color:#e8eaed;letter-spacing:.14em;text-shadow:0 2px 8px #000">${esc((p.kicker || '').toUpperCase())}</span></div>
<div class="abs" style="left:0;right:0;bottom:0;height:10px;background:var(--red)"></div>`,
});

// Small subtitle, bottom centre. props: {text}
templates.subtitle = (p) => ({
  w: 1920, h: 1080, transparent: true, css: '',
  html: `<div class="abs" style="left:260px;right:260px;bottom:64px;text-align:center"><span style="font:600 40px/1.45 Inter;color:#fff;background:rgba(10,10,10,.72);padding:4px 16px;-webkit-box-decoration-break:clone;box-decoration-break:clone;border-radius:4px">${esc(p.text || '')}</span></div>`,
});

// One bullet of an on-screen point list (the editor animates each one in). props: {text, i, n}
templates.point = (p) => {
  const n = p.n || 1, i = p.i || 0, rowH = 132, top = Math.round(560 - (n * rowH) / 2 + i * rowH);
  return {
    w: 1920, h: 1080, transparent: true, css: '',
    html: `<div class="abs" style="left:110px;top:${top}px;height:${rowH - 18}px;display:flex;align-items:center;gap:26px">
<div style="width:22px;height:22px;background:var(--red);flex:none;box-shadow:0 0 18px rgba(225,6,0,.6)"></div>
<div data-fit-w="1560" style="font:800 70px/1.1 Inter;color:#fff;white-space:nowrap;text-shadow:0 3px 14px rgba(0,0,0,.85);background:rgba(10,10,10,.58);padding:8px 24px 12px">${rich(p.text || '', 'yellow')}</div></div>`,
  };
};

module.exports = templates;
