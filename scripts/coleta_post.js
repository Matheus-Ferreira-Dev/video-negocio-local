// Roda numa página de post/reel do Instagram (aberta no navegador, sem login).
// Acrescenta {c, v, imgs} em localStorage.igdump. Depois: envia.js
await new Promise(r => setTimeout(r, 2500));
const un = s => JSON.parse('"' + s + '"');
const h = document.documentElement.innerHTML.replace(/\\\//g, '/');
const v = [...h.matchAll(/"video_versions":\[\{[^\]]*?"url":"(https:[^"]+)"/g)].map(x => un(x[1]));
const im = [...h.matchAll(/"candidates":\[\{[^\]]*?"url":"(https:[^"]+)"/g)].map(x => un(x[1]));
const cap = (h.match(/"caption":\{[^{}]*?"text":"((?:[^"\\]|\\.)*)"/) || [])[1];
const d = JSON.parse(localStorage.igdump || '[]');
d.push({ c: location.pathname, v: v[0] || null, imgs: [...new Set(im)].slice(0, 10), cap: cap ? un(cap).slice(0, 600) : null });
localStorage.igdump = JSON.stringify(d);
({ n: d.length, nv: v.length, ni: im.length, cap: cap ? un(cap).slice(0, 140) : null })
