// Génère les SVG des trois pistes : logos/<piste>/{mark,lockup}-{bw,color}.svg
// Usage : cd tools && npm i && node build-logos.mjs
// Les tracés « peints » sont générés avec un hasard à graine fixe : le même script donne toujours les mêmes fichiers.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import opentype from 'opentype.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(HERE, '..', 'logos');
const r2 = n => Math.round(n * 100) / 100;

// ---------- hasard à graine fixe ----------
function rng(seed) {
  let a = seed >>> 0;
  return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function wobble(rand, k = 3) { // bruit basse fréquence : somme de sinus
  const parts = Array.from({ length: k }, (_, i) => ({ f: 1 + i * 1.7 + rand(), p: rand() * Math.PI * 2, a: 1 / (i + 1) }));
  const sum = parts.reduce((s, q) => s + q.a, 0);
  return t => parts.reduce((s, q) => s + q.a * Math.sin(q.f * Math.PI * 2 * t + q.p), 0) / sum;
}
// lissage : points -> chemin fermé en courbes quadratiques par les milieux
function smoothClosed(pts) {
  const n = pts.length; const mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  let d = `M${r2(mid(pts[n - 1], pts[0])[0])} ${r2(mid(pts[n - 1], pts[0])[1])}`;
  for (let i = 0; i < n; i++) { const p = pts[i], m = mid(p, pts[(i + 1) % n]); d += `Q${r2(p[0])} ${r2(p[1])} ${r2(m[0])} ${r2(m[1])}`; }
  return d + 'Z';
}

// ---------- un coup de pinceau : du point A au point B, largeur w ----------
function brush({ a, b, w, seed, bow = 0, teeth = 5, roundStart = false, roundEnd = false, roughness = 1 }) {
  const rand = rng(seed);
  const dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy);
  const ux = dx / len, uy = dy / len, nx = -uy, ny = ux;
  const top = wobble(rand), bot = wobble(rand), wid = wobble(rand, 2);
  const N = 30, L = [], R = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const c = [a[0] + dx * t + nx * bow * Math.sin(Math.PI * t), a[1] + dy * t + ny * bow * Math.sin(Math.PI * t)];
    const taper = t < 0.1 ? 0.86 + 1.4 * t : t > 0.9 && !roundEnd ? 1 - (t - 0.9) * 1.1 : 1;
    const half = (w / 2) * taper * (1 + 0.06 * wid(t));
    const jt = (rand() - 0.5) * 0.025 * w * roughness, jb = (rand() - 0.5) * 0.025 * w * roughness;
    L.push([c[0] + nx * (half + top(t) * 0.05 * w * roughness + jt), c[1] + ny * (half + top(t) * 0.05 * w * roughness + jt)]);
    R.push([c[0] - nx * (half + bot(t) * 0.05 * w * roughness + jb), c[1] - ny * (half + bot(t) * 0.05 * w * roughness + jb)]);
  }
  // extrémité « brosse sèche » : quelques dents de longueur inégale
  const cap = [];
  const lastL = L[N], lastR = R[N];
  if (roundEnd) {
    const half = Math.hypot(lastR[0] - lastL[0], lastR[1] - lastL[1]) / 2;
    const cx = (lastL[0] + lastR[0]) / 2, cy = (lastL[1] + lastR[1]) / 2;
    for (let k = 1; k < 8; k++) {
      const ang = Math.PI * (k / 8);
      cap.push([cx + nx * Math.cos(ang) * half + ux * Math.sin(ang) * half * 0.75, cy + ny * Math.cos(ang) * half + uy * Math.sin(ang) * half * 0.75]);
    }
  } else {
    // extrémité « brosse sèche » : quelques dents de longueur inégale
    for (let k = 1; k < teeth * 2; k++) {
      const s = k / (teeth * 2);
      const base = [lastL[0] + (lastR[0] - lastL[0]) * s, lastL[1] + (lastR[1] - lastL[1]) * s];
      const out = k % 2 ? (0.03 + rand() * 0.07) * w : -(0.01 + rand() * 0.02) * w;
      cap.push([base[0] + ux * out, base[1] + uy * out]);
    }
  }
  // départ : arrondi (pression du pinceau), de R[0] à L[0] en passant derrière le point A
  const start = [];
  if (roundStart) {
    const half = Math.hypot(R[0][0] - L[0][0], R[0][1] - L[0][1]) / 2;
    const cx = (L[0][0] + R[0][0]) / 2, cy = (L[0][1] + R[0][1]) / 2;
    for (let k = 1; k < 8; k++) {
      const ang = Math.PI * (k / 8);
      start.push([cx - nx * Math.cos(ang) * half - ux * Math.sin(ang) * half * 0.75, cy - ny * Math.cos(ang) * half - uy * Math.sin(ang) * half * 0.75]);
    }
  }
  const pts = [...L, ...cap, ...R.reverse(), ...start];
  return smoothClosed(pts);
}

// ---------- une touche ronde pressée à la main ----------
function dab({ c, r, seed, amp = 0.07 }) {
  const rand = rng(seed); const wob = wobble(rand, 3); const N = 22; const pts = [];
  const squash = 0.92 + rand() * 0.12, rot = rand() * Math.PI;
  for (let i = 0; i < N; i++) {
    const t = i / N, ang = t * Math.PI * 2;
    const rr = r * (1 + amp * wob(t) + (rand() - 0.5) * 0.02);
    const x = Math.cos(ang) * rr, y = Math.sin(ang) * rr * squash;
    pts.push([c[0] + x * Math.cos(rot) - y * Math.sin(rot), c[1] + x * Math.sin(rot) + y * Math.cos(rot)]);
  }
  return smoothClosed(pts);
}

// ---------- ellipse en chemin ----------
function ellipsePath(cx, cy, rx, ry, rotDeg, ccw = false) {
  const N = 64, a = (rotDeg * Math.PI) / 180, pts = [];
  for (let i = 0; i < N; i++) {
    const t = ((ccw ? -i : i) / N) * Math.PI * 2, x = Math.cos(t) * rx, y = Math.sin(t) * ry;
    pts.push([cx + x * Math.cos(a) - y * Math.sin(a), cy + x * Math.sin(a) + y * Math.cos(a)]);
  }
  return 'M' + pts.map(p => `${r2(p[0])} ${r2(p[1])}`).join('L') + 'Z';
}
function capsule(a, b, w) { // bande à bouts ronds
  const dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy), nx = (-dy / len) * w / 2, ny = (dx / len) * w / 2;
  return `M${r2(a[0] + nx)} ${r2(a[1] + ny)}L${r2(b[0] + nx)} ${r2(b[1] + ny)}A${w / 2} ${w / 2} 0 0 0 ${r2(b[0] - nx)} ${r2(b[1] - ny)}L${r2(a[0] - nx)} ${r2(a[1] - ny)}A${w / 2} ${w / 2} 0 0 0 ${r2(a[0] + nx)} ${r2(a[1] + ny)}Z`;
}

// ---------- les trois marks (viewBox 0 0 100 100) ----------
// Chaque mark rend ses calques ; `ink` remplace toutes les couleurs en noir et blanc.
const PISTES = {
  traverse: {
    font: 'bricolage-85-800.ttf', word: 'Transversale', tracking: -0.01,
    colors: { bar: '#E8461E', stem: '#A3221A' }, ink: '#1F1714',
    // Un T peint en deux gestes : la barre, puis le jambage penché qui la traverse.
    // Une réserve (le blanc du papier) détache le jambage de la barre, en couleur comme en noir.
    build(c) {
      const bar = brush({ a: [8, 29], b: [92, 23], w: 21, seed: 11, bow: -1.5, teeth: 5, roundStart: true });
      const stem = brush({ a: [41, 9], b: [56, 93], w: 21, seed: 29, bow: 1.5, teeth: 4, roundStart: true, roughness: 0.8 });
      return {
        defs: `<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100"><rect width="100" height="100" fill="#fff"/><path d="${stem}" fill="none" stroke="#000" stroke-width="7" stroke-linejoin="round"/></mask>`,
        body: `<path d="${bar}" fill="${c('bar')}" mask="url(#m)"/><path d="${stem}" fill="${c('stem')}"/>`,
      };
    },
  },
  pavillon: {
    font: 'fraunces-600.ttf', word: 'Transversale', tracking: -0.015,
    colors: { outer: '#D42A1E', inner: '#F28A1E', dot: '#D42A1E' }, ink: '#24130F',
    // Le pavillon d'un cuivre vu de biais : des cercles emboîtés qui glissent tous le long d'un même axe en biais.
    // Le vide entre eux est transparent : le mark tient sur n'importe quel fond.
    build(c) {
      const u = [Math.SQRT1_2, Math.SQRT1_2]; // l'axe : vers le bas à droite
      const circ = (r, off, ccw) => ellipsePath(50 + u[0] * off, 50 + u[1] * off, r, r, 0, ccw);
      const outer = circ(47, 0) + circ(34, 10, true);
      const inner = circ(28, 13.5) + circ(16.5, 22, true);
      const dot = circ(10, 26);
      return { defs: '', body: `<path d="${outer}" fill="${c('outer')}" fill-rule="evenodd"/><path d="${inner}" fill="${c('inner')}" fill-rule="evenodd"/><path d="${dot}" fill="${c('dot')}"/>` };
    },
  },
  neuf: {
    font: 'anybody-110-800.ttf', word: 'transversale', tracking: -0.005,
    colors: { line: '#E0321F', a: '#F39424', b: '#F2B53A', c: '#F27560', d: '#F5ADA0', e: '#86361E', f: '#2E5E4E' }, ink: '#1E1A17',
    // Neuf touches pour neuf projets, posées en grille ; la transversale relie les trois de la diagonale.
    build(c) {
      const P = [18, 50, 82];
      const cells = [[0, 0, 'a', 3], [1, 0, 'c', 5], [0, 1, 'b', 7], [2, 1, 'e', 13], [1, 2, 'd', 17], [2, 2, 'f', 19]];
      const dabs = cells.map(([i, j, k, s]) => `<path d="${dab({ c: [P[i], P[j]], r: 11.6, seed: s })}" fill="${c(k)}"/>`).join('');
      const line = brush({ a: [13, 87], b: [87, 13], w: 22, seed: 41, bow: 0.6, roundStart: true, roundEnd: true, roughness: 0.7 });
      return { defs: '', body: `${dabs}<path d="${line}" fill="${c('line')}"/>` };
    },
  },
};

function render(p, mode) {
  const c = k => (mode === 'bw' ? p.ink : p.colors[k]);
  return p.build(c);
}

function wordPath(p, sizeCap) {
  const font = opentype.loadSync(path.join(HERE, 'fonts', p.font));
  const fs0 = 100; // taille d'essai
  const capH = (font.tables.os2.sCapHeight || font.charToGlyph('H').getBoundingBox().y2) / font.unitsPerEm * fs0;
  const size = fs0 * (sizeCap / capH);
  const glyphs = font.stringToGlyphs(p.word);
  let x = 0; const parts = [];
  glyphs.forEach((g, i) => {
    const gp = g.getPath(x, 0, size); parts.push(gp.toPathData(2));
    const kern = i < glyphs.length - 1 ? font.getKerningValue(g, glyphs[i + 1]) : 0;
    x += (g.advanceWidth + kern) / font.unitsPerEm * size + p.tracking * size;
  });
  const bb = new opentype.Path(); glyphs.forEach(() => {});
  return { d: parts.join(''), width: x - p.tracking * size, capH: sizeCap };
}

function svgDoc(viewW, viewH, inner, title) {
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${r2(viewW)} ${r2(viewH)}" role="img" aria-label="${title}"><title>${title}</title>${inner}</svg>\n`;
}

for (const [id, p] of Object.entries(PISTES)) {
  const dir = path.join(OUT, id); fs.mkdirSync(dir, { recursive: true });
  for (const mode of ['bw', 'color']) {
    const m = render(p, mode);
    const defs = m.defs ? `<defs>${m.defs}</defs>` : '';
    fs.writeFileSync(path.join(dir, `mark-${mode}.svg`), svgDoc(100, 100, defs + m.body, `Transversale, piste ${id}`));
    // lockup : le mark (100) + 24 d'espace + le mot, hauteur de capitale 40 centrée sur le mark
    const w = wordPath(p, 38);
    const tx = 100 + 26, ty = 50 + 38 / 2;
    const ink = mode === 'bw' ? p.ink : p.ink;
    const body = `${defs}${m.body}<path transform="translate(${tx} ${ty})" d="${w.d}" fill="${ink}"/>`;
    fs.writeFileSync(path.join(dir, `lockup-${mode}.svg`), svgDoc(tx + w.width + 2, 100, body, `Transversale, piste ${id}`));
  }
  console.log('ok', id);
}
