// Building blocks for the 3D "what if" videos: people, horse, dhol, road, Earth, Moon, stars. All shapes are made here in code.
import * as T from 'three';
export { T };
export const mat = (c, o = {}) => new T.MeshStandardMaterial({ color: c, roughness: .75, ...o });
export const mesh = (g, m, x = 0, y = 0, z = 0) => { const a = new T.Mesh(g, m); a.position.set(x, y, z); a.castShadow = a.receiveShadow = true; return a; };
export const sph = (r, m, x, y, z, w = 20) => mesh(new T.SphereGeometry(r, w, Math.round(w * .7)), m, x, y, z);
export const cyl = (a, b, h, m, x, y, z, s = 16) => mesh(new T.CylinderGeometry(a, b, h, s), m, x, y, z);
export const box = (w, h, d, m, x, y, z) => mesh(new T.BoxGeometry(w, h, d), m, x, y, z);
export const cap = (r, l, m, x, y, z) => mesh(new T.CapsuleGeometry(r, l, 5, 12), m, x, y, z);
export const grp = (...k) => { const g = new T.Group(); k.forEach(a => g.add(a)); return g; };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
// The five movement rules of every video: ease out, anticipation, overlap, stagger, match cut (SKILL.md, rule 6b)
export const out = p => 1 - (1 - clamp(p)) ** 3; // ease out: starts quickly and settles softly
export const wind = (p, k = .05) => { p = clamp(p); return p < .14 ? -k * Math.sin(p / .14 * Math.PI) : out((p - .14) / .86); }; // anticipation: a small step back first, then off, then it settles
export const ease = p => { p = clamp(p); return p * p * (3 - 2 * p); };
export const lerp = (a, b, p) => a + (b - a) * p;
export const rng = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
const SKIN = [0xc98d62, 0xa86d45, 0xd9a273, 0x8f5a38];
const BLACK = mat(0x1a1412), WHITE = mat(0xffffff), GOLD = mat(0xf2b632, { metalness: .55, roughness: .35 });

const CLOTH = {}; // kurta cloth: a woven motif and a gold border, drawn once per colour
function cloth(c) {
  return CLOTH[c] ||= new T.MeshStandardMaterial({ roughness: .8, map: canvasTex(512, 256, (g, w, h) => {
    const b = new T.Color(c), hex = '#' + b.getHexString(), lt = '#' + b.clone().lerp(new T.Color(0xffffff), .38).getHexString(), dk = '#' + b.clone().multiplyScalar(.72).getHexString(); g.fillStyle = hex; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 5; y++) for (let x = 0; x < 12; x++) { const X = (x + (y % 2) * .5) * w / 12 + 10, Y = 26 + y * 42; g.fillStyle = lt; for (let i = 0; i < 4; i++) { g.beginPath(); g.ellipse(X + Math.cos(i * 1.571) * 6, Y + Math.sin(i * 1.571) * 6, 5, 3, i * 1.571, 0, 7); g.fill(); } g.fillStyle = '#ffd45a'; g.beginPath(); g.arc(X, Y, 2.8, 0, 7); g.fill(); }
    g.fillStyle = dk; g.fillRect(0, h - 26, w, 26); g.fillStyle = '#ffc93f'; for (let x = 0; x < 32; x++) { g.beginPath(); g.moveTo(x * 16, h - 4); g.lineTo(x * 16 + 8, h - 22); g.lineTo(x * 16 + 16, h - 4); g.fill(); }
  }) });
}
let CAST = null; export const useCast = c => { CAST = c; }; // the rigged actors of cast.js take over once they are loaded
export function person(o = {}) {
  if (CAST && !o.plain) return CAST.person(o);
  const { kurta = 0xe8467c, pants = 0xfff3dc, turban = 0xff9d1c, skin = 0, moustache = true, beard = 0, woman = false, helmet = false, glasses = false, belly = 0 } = o;
  const K = cloth(kurta), P = mat(pants), S = mat(SKIN[skin % 4]), g = new T.Group(), body = new T.Group(), J = {};
  g.add(body);
  for (const s of [1, -1]) {
    const hip = new T.Group(); hip.position.set(.12 * s, .82, 0);
    const knee = new T.Group(); knee.position.y = -.38;
    hip.add(cap(.085, .26, P, 0, -.18, 0), knee);
    knee.add(cap(.07, .24, P, 0, -.17, 0), (() => { const f = sph(.1, mat(0x8a3b12), 0, -.37, .055, 14); f.scale.set(.78, .55, 1.55); return f; })());
    if (!woman) body.add(hip); J['hip' + s] = hip; J['knee' + s] = knee;
  }
  const up = new T.Group(); up.position.y = .82; body.add(up); J.up = up;
  if (woman) { const sk = cyl(.24, .5, .85, K, 0, -.37, 0, 24); up.add(sk); }
  up.add(cyl(.22, .3 + belly * .5, .5, K, 0, -.06, 0, 20), cap(.215 + belly, .26, K, 0, .3, belly * .5), cyl(.225, .225, .05, GOLD, 0, .52, 0));
  for (let i = 0; i < 3; i++) up.add(sph(.018, GOLD, 0, .22 + i * .11, .215 + belly * 1.45, 8));
  for (const s of [1, -1]) {
    const sh = new T.Group(); sh.position.set(.25 * s, .5, 0);
    const el = new T.Group(); el.position.y = -.27;
    sh.add(cap(.07, .2, K, 0, -.12, 0), el); el.add(cap(.06, .18, K, 0, -.11, 0), cyl(.066, .066, .04, GOLD, 0, -.21, 0), sph(.075, S, 0, -.28, 0, 12));
    up.add(sh); J['sh' + s] = sh; J['el' + s] = el;
  }
  const head = new T.Group(); head.position.y = .84; up.add(head); J.head = head;
  up.add(cyl(.08, .09, .14, S, 0, .6, 0));
  head.add(sph(.25, S, 0, 0, 0, 28), sph(.045, S, 0, -.02, .25, 10), sph(.05, S, .25, 0, 0, 10), sph(.05, S, -.25, 0, 0, 10));
  for (const s of [1, -1]) {
    head.add(sph(.062, WHITE, .09 * s, .055, .205, 14), sph(.032, BLACK, .092 * s, .055, .25, 10));
    const lid = mesh(new T.SphereGeometry(.068, 14, 8, 0, 7, 0, 1.6), S, .09 * s, .055, .205); lid.rotation.x = -1.1; head.add(lid); J['lid' + s] = lid;
    const br = box(.1, .02, .02, beard ? WHITE : BLACK, .09 * s, .145, .225); br.rotation.z = (o.angry ? -.45 : .15) * -s * -1; head.add(br); J['brow' + s] = br;
    if (moustache) { const m = cap(.024, .07, beard ? WHITE : BLACK, .055 * s, -.085, .24); m.rotation.z = 1.25 * s; head.add(m); }
    if (glasses) { const r = mesh(new T.TorusGeometry(.075, .01, 8, 24), BLACK, .09 * s, .055, .25); head.add(r); }
  }
  const mouth = mesh(new T.TorusGeometry(.065, .016, 8, 16, Math.PI), mat(0x7a1f1f), 0, o.angry ? -.17 : -.115, .215); mouth.rotation.z = o.angry ? 0 : Math.PI; head.add(mouth); const om = sph(.052, mat(0x5a1016), 0, -.135, .212, 14); om.scale.set(1.15, .1, .6); om.visible = !o.angry; head.add(om); J.mouth = om;
  if (beard) { const b = new T.Group(), F = mat(0xf7f7f7); for (const [x, y, r] of [[0, -.17, .13], [.1, -.13, .09], [-.1, -.13, .09], [.17, -.06, .06], [-.17, -.06, .06], [0, -.17 - .16 * beard, .115], [0, -.17 - .3 * beard, .085], [0, -.17 - .41 * beard, .05]]) b.add(sph(r, F, x, y, .2 + (r > .1 ? .06 : .02) + Math.max(0, -.2 - y) * .12, 14)); head.add(b); J.beard = b; }
  if (woman) { const v = mesh(new T.SphereGeometry(.3, 24, 16, 0, 7, 0, 1.75), K, 0, .01, -.05); v.rotation.x = -.45; v.material.side = 2; head.add(v, sph(.03, mat(0xd01020), 0, .15, .235, 8)); }
  else if (turban !== null) {
    const M = mat(turban);
    for (let i = 0; i < 4; i++) { const r = mesh(new T.TorusGeometry(.2 - i * .035, .068, 10, 26), M, 0, .14 + i * .062, -.01); r.rotation.x = Math.PI / 2 + (i % 2 ? .16 : -.12); head.add(r); }
    head.add(sph(.12, M, 0, .32, 0, 14), sph(.038, GOLD, 0, .19, .255, 10));
    const f = mesh(new T.ConeGeometry(.06, .24, 10), M, .03, .47, 0); f.rotation.z = Math.PI - .2; f.scale.z = .3; head.add(f); J.plume = f;
  } else head.add((() => { const h = mesh(new T.SphereGeometry(.262, 24, 14, 0, 7, 0, 1.35), beard ? WHITE : BLACK, 0, .015, -.02); h.rotation.x = -.35; return h; })());
  if (o.sehra) for (let i = -5; i <= 5; i++) for (let k = 0; k < 6; k++) if (Math.abs(i) > 2) head.add(sph(.02, k % 2 ? GOLD : mat(0xff7a1a), Math.sin(i * .2) * .27, .1 - k * .055, Math.cos(i * .2) * .275, 6));
  if (o.garland) for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283; up.add(sph(.042, mat(i % 2 ? 0xff8a00 : 0xffc21a), Math.sin(a) * .2, .32 + Math.cos(a) * .25, .2 + (a > 1.5 && a < 4.8 ? .06 : -.03), 8)); }
  if (helmet) { const h = new T.Mesh(new T.SphereGeometry(.47, 28, 20), new T.MeshStandardMaterial({ color: 0xbfe6ff, transparent: true, opacity: .2, roughness: .05, metalness: .3 })); h.position.y = .08; head.add(h, cyl(.27, .3, .07, mat(0xdfe6ee), 0, -.26, 0, 24)); const pk = box(.34, .42, .16, mat(0xe6ebf2), 0, .32, -.29); up.add(pk); }
  g.J = J; g.o = o; g.seed = (kurta % 97) / 97 + skin * .37; return g;
}
// Dancing. One beat = 1/1.75 s, the tempo of the dhol track. Hips lead, chest follows, then arms, then head:
// the small delays between them are what stops a dancer looking like a robot.
const wave = (b, d = 0) => Math.sin(b - d), pop = x => Math.pow(Math.abs(Math.sin(x)), .62);
const JN = ['up', 'head', 'sh1', 'sh-1', 'el1', 'el-1', 'hip1', 'hip-1', 'knee1', 'knee-1'];
export function dance(p, kind, t, ph = 0) {
  if (p.rig) return CAST.act(p, kind, t, ph); // flow from one move into the next over about half a beat
  const beats = t * 1.75 + p.seed * 16, u = (beats % 4) / 4, w = u < .16 ? ease(u / .16) : 1;
  if ((kind !== 'bhangra' && kind !== 'clap') || w >= 1) return pose(p, kind, t, ph, 0);
  const all = [...JN.map(j => p.J[j]), p.children[0]]; pose(p, kind, t, ph, -1); const A = all.map(o => [o.position.clone(), o.quaternion.clone()]);
  pose(p, kind, t, ph, 0); all.forEach((o, i) => { o.position.lerpVectors(A[i][0], o.position, w); o.quaternion.slerpQuaternions(A[i][1], o.quaternion.clone(), w); });
}
function pose(p, kind, t, ph, prev) {
  const J = p.J, b = t * Math.PI * 2 * 1.75 + ph * .35, B = b / 2, hit = pop(B), body = p.children[0];
  const S = (a, x, z, e, y = 0) => { J['sh' + a].rotation.set(x, y * a, z * a); J['el' + a].rotation.set(e, 0, 0); };
  const L = (a, x, k, z = 0) => { J['hip' + a].rotation.set(x, 0, z * a); J['knee' + a].rotation.x = k; };
  const hips = (x, tw = 0, lean = 0) => { body.position.x = x * .09; body.rotation.y = tw; J.up.rotation.set(lean, -tw * .6, -x * .16); };
  J.up.rotation.set(0, 0, 0); J.head.rotation.set(0, 0, 0); body.position.x = 0; body.rotation.set(0, 0, 0); let y = 0, sq = 0, spin = 0, sing = .5;
  if (kind === 'bhangra' || kind === 'clap') { // eight-beat routine: each dancer starts on a different move
    const bar = Math.max(0, Math.floor((t * 1.75 + p.seed * 16) / 4) + prev), u = ((t * 1.75 + p.seed * 16) % 4) / 4, mv = kind === 'clap' ? [3, 4, 3, 1][bar % 4] : [0, 1, 0, 2][bar % 4], s = wave(B), s2 = wave(b), d = wave(b, .7), e = wave(b, 1.2);
    if (mv === 0) { S(1, -2.75 + d * .28, .5 + .18 * d, -.55 - .4 * e); S(-1, -2.75 - d * .28, .5 - .18 * d, -.55 + .4 * e); const k = Math.max(0, s), q = Math.max(0, -s); L(1, -k * 1.35, k * 1.55, .12 + k * .3); L(-1, -q * 1.35, q * 1.55, .12 + q * .3); hips(s, s * .22, -.05 + .1 * hit); y = hit * .2; J.head.rotation.z = -wave(B, .5) * .24; }
    else if (mv === 1) { S(1, -2.9, .25 + .1 * d, -.2 + .15 * d); S(-1, -.35, .75, -1.75, .3); L(1, -.25 - .25 * hit, .55 * hit, .1); L(-1, -.15, .35 * hit, .2); hips(s2 * .9, s * .35, .06); J.up.position.y = .82 + Math.max(0, d) * .035; y = -.05 + hit * .06; J.head.rotation.set(.12 * e, s * .3, d * .1); }
    else if (mv === 2) { spin = prev ? 0 : ease(u) * 6.283; S(1, -1.75, .95, -.15); S(-1, -1.75, .95, -.15); L(1, -.4 * hit, .7 * hit, .1); L(-1, -.4 * (1 - hit), .7 * (1 - hit), .1); y = .05 + .1 * hit; hips(s * .4, 0, -.05); }
    else if (mv === 3) { const q = .34 * Math.abs(wave(B, .3)); S(1, -2.75, .12 + q, -.5); S(-1, -2.75, .12 + q, -.5); L(1, s * .45, .25 + .2 * hit); L(-1, -s * .45, .25 + .2 * hit); hips(s, s * .45, 0); y = hit * .12; J.head.rotation.z = -d * .14; }
    else { S(1, -1.55 + .5 * d, .75, -1.1 + .5 * e, .2); S(-1, -1.55 - .5 * d, .75, -1.1 - .5 * e, .2); L(1, -.2 * hit, .45 * hit); L(-1, -.2 * hit, .45 * hit); hips(s2 * 1.25, s * .3, .04); y = hit * .05; J.head.rotation.z = d * .18; }
    if (mv !== 1) J.up.position.y = .82; sq = (hit - .5) * .07; sing = .25 + .75 * Math.max(0, wave(B, .4));
  }
  else if (kind === 'nagin') { const q = b * .5, w = wave(q), v = wave(q, .9), z = Math.cos(q); S(1, -2.55 + .12 * v, -.1, -.8 + .15 * z); S(-1, -2.55 + .12 * v, -.1, -.8 + .15 * z); J.up.rotation.set(.34 + .3 * w, w * .55, z * .5); J.head.rotation.set(-.28 - .2 * v, v * .25, -Math.cos(q - .9) * .42); L(1, -1.15 - .12 * w, 1.65); L(-1, -.6 + .12 * w, 1.35); body.position.x = z * .14; y = -.23 + .07 * w; sing = .2; }
  else if (kind === 'dhol') { const s = wave(B), d = wave(b, .5), k = Math.pow(Math.max(0, d), .5), q = Math.pow(Math.max(0, -d), .5); S(1, -1.15 + .75 * k, .62, -1.05 + .3 * k); S(-1, -1.15 + .75 * q, .62, -1.05 + .3 * q); L(1, -.55 * Math.max(0, s), .8 * Math.max(0, s), .1); L(-1, -.55 * Math.max(0, -s), .8 * Math.max(0, -s), .1); hips(s * .9, s * .25, .08 * hit); y = hit * .13; sq = (hit - .5) * .06; J.head.rotation.set(.2 * wave(b, .8), 0, -wave(B, .5) * .28); sing = hit; }
  else if (kind === 'lamp') { const s = wave(B); S(1, -2.75, .22, -.4); S(-1, -2.75, .22, -.4); L(1, s * .4, .25 + .15 * hit); L(-1, -s * .4, .25 + .15 * hit); y = hit * .04; J.up.rotation.z = s * .05; J.head.rotation.y = wave(t * 1.3, p.seed * 6) * .35; sing = .1; }
  else if (kind === 'sulk') { const h = clamp(Math.sin(t * 1.9) * 3, -1, 1); S(1, -1.0, -.25, -1.2, -.95); S(-1, -.8, -.25, -1.2, -.95); L(1, -1.5, 1.5); L(-1, -1.5 + .22 * Math.max(0, wave(t * 12)), 1.5); J.up.rotation.x = -.04 + .035 * Math.sin(t * 5); J.head.rotation.set(-.08 + .05 * Math.sin(t * 5), .2 + h * .42, .1); }
  else if (kind === 'ride') { const s = wave(B), d = wave(B, .5); S(1, -2.5 + .3 * d, .5, -.5 - .3 * d); S(-1, -.7, .15, -.7); L(1, -1.05, 1.0); L(-1, -1.05, 1.0); J.hip1.rotation.z = .55; J['hip-1'].rotation.z = -.55; J.up.rotation.set(.05 * wave(b), s * .12, s * .09); J.head.rotation.set(.08 * wave(b, .6), 0, -d * .15); y = hit * .05; sing = .3; }
  else if (kind === 'stand') { const s = Math.sin(t * 2.2 + ph); S(1, -.1 + .04 * s, .13, -.25); S(-1, -.1 - .04 * s, .13, -.25); L(1, 0, 0); L(-1, 0, 0); J.up.rotation.z = .02 * s; J.head.rotation.set(.03 * s, .18 * Math.sin(t * 1.1 + ph), 0); sing = 0; }
  else if (kind === 'jump') { const s = wave(t * 5 + ph); S(1, -2.7 + .15 * s, .7 + .2 * s, -.3); S(-1, -2.7 - .15 * s, .7 - .2 * s, -.3); L(1, -.8 + .35 * s, 1.1); L(-1, .3 - .35 * s, .85); J.up.rotation.set(-.12, 0, s * .1); J.head.rotation.x = -.15; sing = 1; }
  body.position.y = y; body.rotation.y += spin; body.scale.set(1 - sq * .6, 1 + sq, 1 - sq * .6);
  const bl = (t * .62 + p.seed * 5) % 1 > .95 ? 1 : 0; for (const a of [1, -1]) J['lid' + a].rotation.x = p.o.angry ? -.5 + bl * .9 : lerp(-1.15, .45, bl); // blink
  J.mouth.scale.y = .1 + sing * .95; if (J.plume) J.plume.rotation.x = .3 * wave(b, 1.6) * (kind === 'stand' ? .1 : 1);
}
export function dhol(p) {
  const d = grp(); const b = cyl(.2, .2, .55, mat(0xb5281e)); d.add(b, cyl(.215, .215, .05, GOLD, 0, .27, 0), cyl(.215, .215, .05, GOLD, 0, -.27, 0), cyl(.18, .18, .56, mat(0xf6e9cf)));
  for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283, r = box(.012, .5, .012, WHITE, Math.sin(a) * .205, 0, Math.cos(a) * .205); r.rotation.y = a; r.rotation.z = i % 2 ? .12 : -.12; d.add(r); }
  d.rotation.z = Math.PI / 2; d.position.set(0, .12, .42); p.J.up.add(d); return p;
}
export function lamp(p) { // light carrier: a branched lamp held overhead
  const g = grp(cyl(.02, .02, .7, GOLD, 0, 1.45, 0)), L = new T.MeshStandardMaterial({ color: 0xfff2c0, emissive: 0xffc552, emissiveIntensity: 1.7 });
  g.add(sph(.1, L, 0, 1.92, 0, 14));
  for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; g.add(sph(.065, L, Math.sin(a) * .3, 1.72, Math.cos(a) * .3, 10)); const r = cyl(.012, .012, .3, GOLD, Math.sin(a) * .15, 1.68, Math.cos(a) * .15, 6); r.rotation.set(Math.cos(a) * 1.4, 0, -Math.sin(a) * 1.4); g.add(r); }
  p.J.up.add(g); return p;
}
export function horse(helmet) {
  const W = mat(0xf7f2ea), M = mat(0xd9cdbd), R = mat(0xc2185b), g = new T.Group(), b = new T.Group(); g.add(b); g.legs = [];
  const bd = cap(.36, .95, W, 0, 1.15, 0); bd.rotation.x = Math.PI / 2; b.add(bd);
  for (const [x, z] of [[.2, .5], [-.2, .5], [.2, -.5], [-.2, -.5]]) { const h = new T.Group(); h.position.set(x, .95, z); h.add(cap(.085, .7, W, 0, -.42, 0), cyl(.1, .11, .12, mat(0x4a3a30), 0, -.88, 0)); b.add(h); g.legs.push(h); }
  const n = new T.Group(); n.position.set(0, 1.35, .68); n.rotation.x = .5; n.add(cap(.17, .55, W, 0, .3, 0)); b.add(n); g.neck = n;
  const h = new T.Group(); h.position.set(0, .72, .05); h.rotation.x = .75; n.add(h);
  const m = cap(.135, .32, W, 0, -.02, .16); m.rotation.x = Math.PI / 2; h.add(m, sph(.12, M, 0, -.03, .38, 14));
  for (const s of [1, -1]) { h.add(sph(.04, BLACK, .125 * s, .06, .12, 10), sph(.018, BLACK, .05 * s, .0, .5, 6)); const e = mesh(new T.ConeGeometry(.05, .16, 8), W, .08 * s, .18, -.06); h.add(e); }
  for (let i = 0; i < 8; i++) n.add(sph(.075, M, 0, .05 + i * .1, -.16, 8)); 
  h.add(mesh(new T.ConeGeometry(.05, .35, 8), R, 0, .3, .03), sph(.045, GOLD, 0, .13, .13, 8));
  const cl = mesh(new T.CylinderGeometry(.41, .43, .8, 24, 1, true, -2.1, 4.2), R, 0, 1.15, -.02); cl.rotation.x = Math.PI / 2; cl.rotation.y = 0; cl.material.side = 2; cl.rotation.set(Math.PI / 2, Math.PI, 0); b.add(cl);
  for (let i = -8; i <= 8; i++) for (const z of [.38, -.42]) b.add(sph(.03, GOLD, Math.sin(i * .25) * .44, 1.15 + Math.cos(i * .25) * .44, z, 6));
  const tl = cap(.07, .55, M, 0, 1.0, -.98); tl.rotation.x = .35; b.add(tl);
  if (helmet) { const q = new T.Mesh(new T.SphereGeometry(.48, 24, 18), new T.MeshStandardMaterial({ color: 0xbfe6ff, transparent: true, opacity: .18, roughness: .05 })); q.position.set(0, .02, .2); h.add(q); }
  g.step = t => { const a = t * Math.PI * 1.75; g.legs.forEach((l, i) => l.rotation.x = Math.sin(a + (i === 0 || i === 3 ? 0 : Math.PI)) * .35); b.position.y = Math.abs(Math.sin(a)) * .06; b.rotation.x = Math.sin(a * 2) * .02; n.rotation.x = .5 + Math.sin(a - .6) * .11; h.rotation.x = .75 + Math.sin(a - 1.2) * .1; tl.rotation.z = Math.sin(a * .5) * .3; };
  return g;
}
const COLS = [0xe8467c, 0x18a999, 0x6a4cd6, 0xf26a1b, 0x2f7de1, 0xd4a017, 0x9c2fae, 0x3fae49], TURB = [0xffb21c, 0xff5a7a, 0x23c4b2, 0xffd84a, 0xe5484d, 0x8a5cf0];
export function baraat({ helmet = false, old = false, dancers = 8, gap = 1 } = {}) {
  const g = new T.Group(), acts = [], r = rng(77);
  const put = (p, k, x, z, ph = 0, ry = 0) => { p.position.set(x, 0, z); p.rotation.y = ry; g.add(p); acts.push([p, k, ph]); return p; };
  for (let i = 0; i < dancers; i++) {
    const row = Math.floor(i / 3), x = (i % 3 - 1) * 1.25 + (row % 2 ? .45 : 0) + (r() - .5) * .3;
    put(person({ kurta: COLS[i % 8], turban: i % 4 === 3 ? null : TURB[i % 6], skin: i, helmet, beard: old && i % 4 !== 1 ? (i % 2 ? .7 : .45) : 0, woman: i % 4 === 1, moustache: i % 4 !== 1, glasses: i % 5 === 2, belly: i % 3 === 0 ? .07 : 0 }), ['bhangra', 'clap', 'bhangra'][i % 3], x, 3.6 - row * 1.4 * gap, r() * .9, (r() - .5) * .8);
  }
  for (const s of [1, -1]) put(dhol(person({ kurta: 0xffe9b8, turban: 0xd91e36, skin: 1, helmet, beard: old ? .5 : 0 })), 'dhol', 1.15 * s, -.6 * gap, s > 0 ? 0 : .5, -.15 * s);
  for (const s of [1, -1]) for (let i = 0; i < 3; i++) put(lamp(person({ kurta: 0xb3202a, turban: 0xb3202a, pants: 0x2a2a35, skin: i, helmet, beard: old ? .4 : 0 })), 'lamp', 2.7 * s, 3.4 - i * 2.7, i);
  const h = horse(helmet); h.position.set(0, 0, -3); g.add(h);
  const gr = person({ kurta: 0xfff0cf, pants: 0xb71c3b, turban: 0xd3174a, sehra: true, garland: true, helmet, beard: old ? 1.1 : 0, skin: 2 }); gr.position.set(0, .78, -3.05); g.add(gr); acts.push([gr, 'ride', 0]);
  g.groom = gr; g.horse = h; g.acts = acts;
  g.update = (t, over) => { acts.forEach(([p, k, ph]) => dance(p, over && k !== 'ride' && k !== 'lamp' && k !== 'dhol' ? over : k, t, ph)); h.step(t); };
  return g;
}
export function road(len, w = 6.6, o = {}) {
  const g = new T.Group(), a = box(w, .2, len, mat(o.color || 0x5b5968), 0, -.1, len / 2); g.add(a);
  for (const s of [1, -1]) g.add(box(.16, .24, len, mat(0xffc21a), (w / 2 - .1) * s, -.08, len / 2));
  const n = Math.floor(len / 3), d = new T.InstancedMesh(new T.BoxGeometry(.16, .02, 1.4), mat(0xffffff), n), M = new T.Matrix4(); for (let i = 0; i < n; i++) d.setMatrixAt(i, M.setPosition(0, .012, i * 3 + 1)); d.receiveShadow = true; g.add(d);
  if (o.lights !== false) { // marigold strings and bulbs on posts
    const m = Math.floor(len / 6), L = new T.MeshStandardMaterial({ color: 0xfff0b0, emissive: 0xffb52e, emissiveIntensity: 1.4 }), q = 9;
    const P = new T.InstancedMesh(new T.CylinderGeometry(.05, .05, 2.6, 8), GOLD, m * 2), B = new T.InstancedMesh(new T.SphereGeometry(.085, 8, 6), L, m * 2 * q); let c = 0, e = 0;
    for (let i = 0; i < m; i++) for (const s of [1, -1]) { P.setMatrixAt(c++, M.setPosition(s * w / 2, 1.3, i * 6)); for (let k = 0; k < q; k++) { const u = k / q; B.setMatrixAt(e++, M.setPosition(s * w / 2, 2.55 - Math.sin(u * Math.PI) * .75, (i + u) * 6)); } } g.add(P, B);
  }
  return g;
}
const canvasTex = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; };
let LAND = null; export async function loadLand(url) { LAND = await (await fetch(url)).json(); } // Natural Earth land outlines (public domain), no country borders
let ET; function earthTex() {
  if (ET) return ET; const tp = LAND.transform, arcs = LAND.arcs.map(a => { let x = 0, y = 0; return a.map(([dx, dy]) => { x += dx; y += dy; return [x * tp.scale[0] + tp.translate[0], y * tp.scale[1] + tp.translate[1]]; }); });
  const ring = r => r.flatMap((i, k) => { const a = i < 0 ? [...arcs[~i]].reverse() : arcs[i]; return k ? a.slice(1) : a; });
  return ET = canvasTex(2048, 1024, (c, w, h) => {
    c.fillStyle = '#1767b8'; c.fillRect(0, 0, w, h); const X = l => (l + 180) / 360 * w, Y = l => (90 - l) / 180 * h;
    const gs = LAND.objects.land.geometries || [LAND.objects.land]; const gr = c.createLinearGradient(0, 0, 0, h);[[0, '#f4f8fb'], [.13, '#e6efe9'], [.2, '#6fa35c'], [.33, '#8fae5a'], [.4, '#cdb374'], [.47, '#4f9a4a'], [.6, '#4f9a4a'], [.7, '#b59a5c'], [.86, '#e9f0f2'], [1, '#fff']].forEach(([a, b]) => gr.addColorStop(a, b));
    c.fillStyle = gr; c.strokeStyle = '#d9c78a'; c.lineWidth = 1.5;
    for (const q of gs) for (const poly of q.type === 'Polygon' ? [q.arcs] : q.arcs) { c.beginPath(); for (const r of poly) { ring(r).forEach(([a, b], i) => i ? c.lineTo(X(a), Y(b)) : c.moveTo(X(a), Y(b))); c.closePath(); } c.fill('evenodd'); c.stroke(); }
  });
}
export function earth(r, seg = 64) {
  const e = new T.Mesh(new T.SphereGeometry(r, seg, seg / 2), new T.MeshStandardMaterial({ map: earthTex(), roughness: .85 })), g = grp(e), q = rng(9); g.ball = e;
  const cl = new T.Mesh(new T.SphereGeometry(r * 1.012, seg, seg / 2), new T.MeshStandardMaterial({ transparent: true, depthWrite: false, map: canvasTex(1024, 512, (c, w, h) => { for (let i = 0; i < 130; i++) { const x = q() * w, y = h * (.12 + q() * .76); for (let k = 0; k < 9; k++) { c.fillStyle = `rgba(255,255,255,${.06 + q() * .1})`; c.beginPath(); c.ellipse(x + (q() - .5) * 90, y + (q() - .5) * 16, 14 + q() * 30, 4 + q() * 8, 0, 0, 7); c.fill(); } } }) })); e.add(cl);
  const at = new T.Mesh(new T.SphereGeometry(r * 1.05, seg, seg / 2), new T.ShaderMaterial({ transparent: true, side: 1, depthWrite: false, blending: 2, vertexShader: 'varying vec3 n,v;void main(){n=normalize(normalMatrix*normal);vec4 p=modelViewMatrix*vec4(position,1.);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}', fragmentShader: 'varying vec3 n,v;void main(){float a=pow(clamp(-dot(n,v)*3.2,0.,1.),1.6);gl_FragColor=vec4(.35,.65,1.,1.)*a;}' })); g.add(at);
  return g;
}
export function moon(r, seg = 64) {
  const q = rng(41), t = canvasTex(2048, 1024, (c, w, h) => {
    c.fillStyle = '#d6d3cb'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) { const x = q() * w, y = h * (.2 + q() * .6), R = 40 + q() * 120, g = c.createRadialGradient(x, y, 0, x, y, R); g.addColorStop(0, 'rgba(120,118,118,.5)'); g.addColorStop(1, 'rgba(120,118,118,0)'); c.fillStyle = g; c.fillRect(x - R, y - R, 2 * R, 2 * R); }
    for (let i = 0; i < 420; i++) { const x = q() * w, y = h * (.05 + q() * .9), R = 3 + Math.pow(q(), 5) * 42; c.fillStyle = 'rgba(150,147,142,.75)'; c.beginPath(); c.arc(x, y, R, 0, 7); c.fill(); c.strokeStyle = 'rgba(245,243,236,.85)'; c.lineWidth = Math.max(1, R * .16); c.beginPath(); c.arc(x, y, R, 2.4, 5.6); c.stroke(); c.strokeStyle = 'rgba(95,92,90,.6)'; c.beginPath(); c.arc(x, y, R, -.6, 2.2); c.stroke(); }
  });
  return new T.Mesh(new T.SphereGeometry(r, seg, seg / 2), new T.MeshStandardMaterial({ map: t, roughness: 1, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: .28 }));
}
export function stars(n = 1600, R = 900) { const q = rng(5), p = [], c = []; for (let i = 0; i < n; i++) { const u = q() * 2 - 1, a = q() * 6.283, s = Math.sqrt(1 - u * u); p.push(R * s * Math.cos(a), R * u, R * s * Math.sin(a)); const b = .45 + q() * .55; c.push(b, b, b * (.85 + q() * .15)); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('color', new T.Float32BufferAttribute(c, 3)); return new T.Points(g, new T.PointsMaterial({ size: 3.2, sizeAttenuation: false, vertexColors: true, fog: false })); }
export function lights(s, { sun = 3, hemi = 1.2, dir = [6, 14, 9], color = 0xfff1da, sky = 0xdfeaff, ground = 0x8a7a88, area = 11, target = [0, 0, 0], ...o } = {}) {
  const d = new T.DirectionalLight(color, sun); d.position.set(...dir).add(new T.Vector3(...target)); d.target.position.set(...target); d.castShadow = true; d.shadow.mapSize.set(2048, 2048); Object.assign(d.shadow.camera, { left: -area, right: area, top: area, bottom: -area, near: .5, far: 60 }); d.shadow.bias = -.0006; d.shadow.normalBias = .03; const rim = new T.DirectionalLight(o.rim ?? 0xff8ad0, 1.0); rim.position.set(-dir[0] * 1.2, 7, -12); s.add(d, d.target, rim, new T.HemisphereLight(sky, ground, hemi)); return d;
}
export function label(txt, w, h, bg, fg = '#fff', font = 'Anton') { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshStandardMaterial({ side: 2, emissive: 0xffffff, emissiveIntensity: .35, map: canvasTex(1024, Math.round(1024 * h / w), (c, W, H) => { c.fillStyle = bg; c.fillRect(0, 0, W, H); c.strokeStyle = '#ffc21a'; c.lineWidth = 18; c.strokeRect(9, 9, W - 18, H - 18); let z = H * .62; c.font = `${z}px ${font}`; while (c.measureText(txt).width > W * .88) c.font = `${z -= 4}px ${font}`; c.fillStyle = fg; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(txt, W / 2, H * .54); }) })); m.material.emissiveMap = m.material.map; m.castShadow = true; return m; }
export function station() {
  const g = new T.Group(), W = mat(0xe9edf2, { metalness: .3, roughness: .4 }), B = mat(0x20407a, { metalness: .4, roughness: .3 });
  for (const [l, x] of [[3, 0]]) { const a = cyl(.42, .42, l, W, x, 0, 0); a.rotation.x = Math.PI / 2; g.add(a); } const c = cyl(.36, .36, 2.2, W); c.rotation.z = Math.PI / 2; g.add(c, box(9, .12, .12, W));
  for (const x of [-4, -2.9, 2.9, 4]) for (const z of [1.45, -1.45]) { g.add(box(.85, .04, 2.4, B, x, 0, z)); for (let i = -2; i <= 2; i++) g.add(box(.86, .05, .03, W, x, 0, z + i * .45)); } return g;
}
export function confetti(n = 220, seed = 3) { const q = rng(seed), g = new T.InstancedMesh(new T.PlaneGeometry(.09, .14), new T.MeshStandardMaterial({ side: 2, color: 0xffffff }), n), P = [], c = new T.Color(); for (let i = 0; i < n; i++) { P.push([(q() - .5) * 9, q() * 7, (q() - .5) * 9, q() * 6, 1 + q()]); g.setColorAt(i, c.setHex([0xff8a00, 0xffc21a, 0xe8467c, 0x23c4b2, 0xffffff][i % 5])); } const o = new T.Object3D(); g.update = (t, sp = 1.3) => { P.forEach(([x, y, z, r, v], i) => { o.position.set(x + Math.sin(t * 2 + r) * .25, (((y - t * v * sp) % 7) + 7) % 7, z); o.rotation.set(t * 3 * v + r, r, t * 2 + r); o.updateMatrix(); g.setMatrixAt(i, o.matrix); }); g.instanceMatrix.needsUpdate = true; }; g.update(0); g.frustumCulled = false; return g; }
