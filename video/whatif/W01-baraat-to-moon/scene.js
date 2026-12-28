// W01: an Indian baraat dances all the way to the Moon.
import { T, mat, box, sph, cyl, mesh, grp, person, dance, dhol, baraat, road, earth, moon, stars, lights, label, station, confetti, horse, clamp, ease, lerp } from 'kit';
const V = (x, y, z) => new T.Vector3(x, y, z);
const look = (cam, p, q, fov) => { cam.position.set(...p); cam.lookAt(...q); if (fov) cam.fov = fov; };
const mix = (a, b, p) => a.map((x, i) => lerp(x, b[i], p));
const base = (bg, fog) => { const s = new T.Scene(); s.background = new T.Color(bg); if (fog) s.fog = new T.Fog(bg, ...fog); return s; };
function ribbon(pts, w, m, n = 160) { const cv = new T.CatmullRomCurve3(pts), P = [], I = []; for (let i = 0; i <= n; i++) { const p = cv.getPointAt(i / n), t = cv.getTangentAt(i / n), u = V(1, 0, 0); P.push(p.x + u.x * w, p.y, p.z + u.z * w, p.x - u.x * w, p.y, p.z - u.z * w); if (i < n) { const k = i * 2; I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const r = new T.Mesh(g, m); r.curve = cv; r.receiveShadow = true; r.total = I.length; return r; }
function town(s) { // small night town on both sides
  const q = (i, k) => ((Math.sin(i * 91.7 + k * 13.3) * 43758.5) % 1 + 1) % 1, C = [0xf28c5a, 0xf2b85a, 0x5ab0a8, 0xe07a9a, 0x8a7fd0, 0xe5d2a8], L = new T.MeshStandardMaterial({ color: 0xffe9a8, emissive: 0xffc95e, emissiveIntensity: .9 }), D = mat(0x3a2c4a);
  for (let i = 0; i < 26; i++) for (const e of [1, -1]) { const h = 4 + q(i, e) * 6, w = 4 + q(i, 2 * e) * 2, x = e * (6.6 + w / 2 + q(i, 3) * 1.2), z = i * 6 - 40; s.add(box(w, h, 5.2, mat(C[Math.floor(q(i, 5 * e) * 6)]), x, h / 2, z)); s.add(box(w + .3, .3, 5.5, D, x, h, z)); for (let a = 0; a < 2; a++) for (let b = 0; b < Math.floor(h / 2.4); b++) s.add(box(.06, 1, .9, q(i + a, b) > .35 ? L : D, x - e * (w / 2 + .02), 1.6 + b * 2.2, z - 1.2 + a * 2.4)); }
  const g = box(300, .2, 400, mat(0x57465e), 0, -.22, 60); s.add(g);
}
const spaceSet = (o = {}) => { const s = base(0x05040f); s.add(stars()); lights(s, { sun: 3.4, hemi: .95, sky: 0xcdd6ff, ground: 0x6a5a8a, ...o }); return s; };
const spaceRoad = (s, z = -30, len = 160) => { const r = road(len, 6.6, { color: 0x4a4560 }); r.position.z = z; s.add(r); return r; };

export const scenes = {
  hook({ cam }) {
    const s = base(0x241a4d, [40, 170]); s.add(stars(700)); lights(s, { dir: [-5, 12, 10], sun: 2.8, hemi: 1.5, color: 0xffe2b8, sky: 0xb9b0ff, ground: 0x7a4a6a }); town(s);
    const r = road(150); r.position.z = -46; s.add(r); const b = baraat({ dancers: 9 }); s.add(b); const cf = confetti(); s.add(cf);
    const m = moon(17); m.position.set(6, 62, -150); m.material.fog = false; s.add(m);
    const up = ribbon([V(0, .05, -40), V(0, 1, -70), V(-3, 12, -95), V(-3, 34, -120), V(5, 54, -140)], 3.3, new T.MeshStandardMaterial({ color: 0xffb52e, emissive: 0xff8a1a, emissiveIntensity: .7, side: 2, fog: false })); s.add(up);
    b.rotation.y = 0;
    return { scene: s, big: [{ text: 'BARAAT', at: 0, y: 300, size: 210 }, { text: 'CHAAND TAK?', at: .5, y: 505, size: 150, color: '#fff' }],
      update(t, d) { b.update(t); cf.update(t); b.position.z = t * .5; if (t < 1.5) look(cam, [lerp(-1.7, 1.2, t / 1.5), 1.0, 9.6 - t * .5], [0, 2.1, 0], 58); else { const p = ease((t - 1.5) / (d - 1.5)); look(cam, mix([0, 4, 12], [0, 8.5, 25], p), mix([0, 5, -10], [1, 23, -60], p), 62); } } };
  },
  speed({ cam }) {
    const s = base(0x3a2a63, [40, 150]); lights(s, { dir: [8, 12, 8], hemi: 1.5, sky: 0xc9c0ff, ground: 0x7a4a6a }); town(s); const r = road(150); r.position.z = -46; s.add(r); const b = baraat({}); s.add(b);
    const post = grp(cyl(.09, .09, 2.6, mat(0xffffff), 0, 1.3, 0)), l = label('1 KM', 1.9, 1.1, '#0b7a53'); l.position.set(0, 2.7, .1); post.add(l); post.position.set(-3.1, 0, 7.5); s.add(post);
    const ck = grp(), f = cyl(1.25, 1.25, .16, mat(0xffffff)); f.rotation.x = Math.PI / 2; ck.add(f, mesh(new T.TorusGeometry(1.25, .13, 10, 40), mat(0xe8467c))); for (let i = 0; i < 12; i++) ck.add(box(.07, .2, .05, mat(0x222222), Math.sin(i * .5236) * 1.02, Math.cos(i * .5236) * 1.02, .1)); const hh = grp(box(.11, .62, .06, mat(0x222222), 0, .28, .13)), mh = grp(box(.07, .95, .06, mat(0xe8467c), 0, .43, .17)); ck.add(hh, mh); ck.position.set(1.15, 3.45, 5.2); ck.scale.setScalar(.85); s.add(ck);
    return { scene: s, big: [{ text: '1 KM', at: 1.35, y: 300, size: 210 }, { text: '= 2 GHANTE', at: 2.45, y: 500, size: 150, color: '#fff' }], notes: [{ text: 'Humara andaza (asli baraat aur bhi slow!)', at: 1.6 }],
      update(t, d) { b.update(t); b.position.z = t * .35; ck.visible = t >= 1.35; mh.rotation.z = -t * 6.283 * 2 / d; hh.rotation.z = -t * .5236 * 2 / d; const p = t / d; if (t < 1.35) look(cam, mix([5.5, 1.5, 5.5], [4.6, 1.7, 7], t / 1.35), [0, 1.5, 1], 50); else look(cam, mix([-.4, 2.2, 13.8], [-.2, 2.4, 12.8], p), [-.1, 3.5, 4], 52); } };
  },
  nagin({ cam }) {
    const s = base(0x4a1f57, [25, 90]); lights(s, { dir: [4, 11, 9], hemi: 1.5, sky: 0xffc9e6, ground: 0x7a4a6a }); town(s); const r = road(110); r.position.z = -46; s.add(r); const cf = confetti(160, 8); s.add(cf);
    const a = person({ kurta: 0x18a999, turban: 0xffb21c, belly: .08, skin: 1 }), b = person({ kurta: 0xf26a1b, turban: null, skin: 0, glasses: true }), c = person({ kurta: 0xe8467c, woman: true, moustache: false, skin: 2 }), e = person({ kurta: 0x2f7de1, turban: 0xff5a7a, skin: 3 }), d = dhol(person({ kurta: 0xffe9b8, turban: 0xd91e36, skin: 1 }));
    a.position.set(-.75, 0, 1.1); b.position.set(.85, 0, .8); c.position.set(-1.9, 0, -1.4); e.position.set(1.9, 0, -1.5); d.position.set(0, 0, -1.6); s.add(a, b, c, e, d);
    return { scene: s, big: [{ text: '10 KADAM', at: .15, y: 300, size: 170, end: 1.05 }, { text: 'NAAGIN DANCE!', at: 1.05, y: 330, size: 190, pulse: true }],
      update(t) { dance(a, 'nagin', t, 0); dance(b, 'nagin', t, 1.8); dance(c, 'clap', t); dance(e, 'clap', t, 1); dance(d, 'dhol', t); cf.update(t); a.rotation.y = Math.sin(t * 2) * .5 + .3; b.rotation.y = Math.sin(t * 2 + 1) * .5 - .3; look(cam, [Math.sin(t * 1.1) * 1.8, 1.35 + t * .12, 6.1 - t * .5], [0, 1.45, 0], 50); return t > 1.05 && t < 1.3 ? .06 : 0; } };
  },
  road({ cam }) {
    const s = spaceSet({ dir: [-30, 25, 40], hemi: .6 }), e = earth(9), m = moon(3.4); e.position.set(-5, -13, 0); e.ball.rotation.set(-.62, -2.9, 0); m.position.set(5.5, 19, -14); s.add(e, m);
    const r = ribbon([V(-5, -5.6, 5), V(-4.2, -1, 7), V(0, 6, 4), V(3.6, 12, -6), V(5, 16.2, -11.6)], .42, new T.MeshStandardMaterial({ color: 0xffb52e, emissive: 0xff8a1a, emissiveIntensity: .75, side: 2 })); s.add(r); const dot = sph(.33, new T.MeshStandardMaterial({ color: 0xff4f8b, emissive: 0xff2f78, emissiveIntensity: 1.2 })); s.add(dot);
    return { scene: s, big: [{ count: { to: 384000, dur: 2.0, post: ' KM' }, at: 2.05, y: 330, size: 170 }], notes: [{ text: 'Ausat doori: lagbhag 3,84,400 km. Chitra scale mein nahi hai', at: 2.1 }],
      update(t, d) { const p = ease(t / 2.6); r.geometry.setDrawRange(0, Math.max(6, Math.floor(r.total / 3 * p) * 3)); dot.position.copy(r.curve.getPointAt(Math.min(.999, p))); e.ball.rotation.y = -2.9 + t * .05; m.rotation.y = t * .06; look(cam, mix([-9, -3, 17], [2, 5, 47], ease(t / 2.4)), mix([-3.5, -5, 0], [0, 4, 0], ease(t / 2.4)), 50); } };
  },
  space({ cam }) {
    const s = base(0x5aa6ee), st = stars(); st.material.transparent = true; s.add(st); lights(s, { dir: [7, 13, 9], hemi: 1.1 }); const e = earth(300, 128); e.position.set(0, -318, -120); e.ball.rotation.set(.5, -2.9, 0); s.add(e); const r = spaceRoad(s); const b = baraat({}); s.add(b);
    const gate = grp(cyl(.12, .12, 5, mat(0xe8467c), -3.4, 2.5, 0), cyl(.12, .12, 5, mat(0xe8467c), 3.4, 2.5, 0)), l = label('SPACE SHURU', 6.6, 1.3, '#4b1fa8'); l.position.y = 4.4; gate.add(l); gate.position.z = 5.5; s.add(gate); const A = new T.Color(0x5aa6ee), B = new T.Color(0x05040f);
    return { scene: s, big: [{ text: '8 DIN', at: .1, y: 300, size: 200 }, { count: { to: 100, dur: 1.5, post: ' KM UPAR' }, at: .7, y: 480, size: 120, color: '#fff' }],
      update(t, d) { b.update(t); b.position.z = -4 + t * 2.4; const p = ease(t / d * 1.25); s.background.lerpColors(A, B, p); st.material.opacity = p; look(cam, mix([5, 2.6, 13], [2.6, 5, 21], p), [0, 3.6, 2.2 + t], 54); } };
  },
  noair({ cam }) {
    const s = spaceSet(), e = earth(60, 96); e.position.set(-25, -52, -90); e.ball.rotation.y = -2.7; s.add(e); spaceRoad(s); const b = baraat({ helmet: true }); s.add(b);
    const w = []; for (let i = 0; i < 5; i++) { const r = mesh(new T.TorusGeometry(1, .045, 8, 48), new T.MeshBasicMaterial({ color: 0xffc21a, transparent: true })); r.castShadow = false; w.push(r); s.add(r); }
    return { scene: s, big: [{ text: 'HAWA = 0', at: 1.15, y: 300, size: 200 }, { text: 'AAWAAZ = 0', at: 2.1, y: 500, size: 160, color: '#fff' }],
      update(t, d) { b.update(t); w.forEach((r, i) => { const q = (t * 1.1 + i / 5) % 1, lim = lerp(1, .12, ease((t - 1) / 1.2)); r.position.set(1.15, 1.35, .1); r.scale.setScalar(.3 + q * 2.4 * lim); r.material.opacity = (1 - q) * lim; }); const p = t / d; look(cam, mix([3.5, 2.2, 10.5], [2.2, 1.7, 7.4], p), mix([0, 1.6, 1], [.6, 1.6, 0], p), 50); } };
  },
  silent({ cam }) {
    const s = spaceSet(); const e = earth(40, 96); e.position.set(16, 8, -90); e.ball.rotation.y = -2.7; s.add(e); spaceRoad(s); const d1 = dhol(person({ kurta: 0xffe9b8, turban: 0xd91e36, skin: 1, helmet: true })), a = person({ kurta: 0xe8467c, turban: 0xffb21c, helmet: true, skin: 2 }), c = person({ kurta: 0x2f7de1, turban: null, helmet: true, glasses: true }); d1.position.set(0, 0, .4); a.position.set(-1.35, 0, -.9); c.position.set(1.35, 0, -.9); s.add(d1, a, c);
    return { scene: s, big: [{ text: '. . .', at: 1.75, y: 230, size: 260, color: '#fff' }], update(t) { dance(d1, 'dhol', t * 1.25); if (t < 1.9) { dance(a, 'bhangra', t); dance(c, 'clap', t); } else { dance(a, 'stand', t); dance(c, 'stand', t); a.J.head.rotation.y = .7; c.J.head.rotation.y = -.7; } look(cam, [0, 1.55, 5.4 - t * .35], [0, 1.42, 0], 50); } };
  },
  iss({ cam, dur }) {
    const s = spaceSet(), e = earth(120, 128); e.position.set(10, -138, -70); e.ball.rotation.set(.4, -2.8, 0); s.add(e); spaceRoad(s); const b = baraat({ helmet: true }); s.add(b); const i = station(); s.add(i);
    const f = person({ kurta: 0x6b4a2b, turban: null, pants: 0xe9dfc8, belly: .07, angry: true, helmet: true, skin: 1 }), ch = grp(box(.62, .07, .6, mat(0xd91e36), 0, .62, 0), box(.62, .75, .07, mat(0xd91e36), 0, 1.0, -.3)); for (const [x, z] of [[.27, .25], [-.27, .25], [.27, -.25], [-.27, -.25]]) ch.add(cyl(.03, .03, .62, mat(0xd8d8d8), x, .31, z, 8)); const fu = grp(f, ch); f.position.set(0, -.16, 0); fu.position.set(-1.4, 0, 14); s.add(fu); const cut = dur * .56;
    return { scene: s, big: [{ text: '33 DIN', at: .1, y: 300, size: 200, end: cut }, { text: '400 KM UPAR', at: .9, y: 490, size: 130, color: '#fff', end: cut }, { text: 'FUFAJI', at: cut + .05, y: 290, size: 190 }, { text: 'NAARAAZ!', at: cut + .75, y: 490, size: 180, color: '#ff5d6c', pulse: true }],
      update(t) { b.update(t); dance(f, 'sulk', t); b.position.z = t < cut ? t * .5 : 4; i.position.set(lerp(-4.5, 4.5, t / cut), 6.2, -3); i.rotation.set(.35, .6 + t * .12, .1); if (t < cut) look(cam, mix([2.2, 2.2, 13.5], [1.2, 2.1, 12.5], t / cut), [0, 3.9, 0], 56); else { const p = (t - cut) / (dur - cut); look(cam, mix([-.5, 1.5, 18.6], [-.9, 1.45, 17.2], p), [-1.15, 1.3, 14], 48); } } };
  },
  food({ cam }) {
    const s = spaceSet({ area: 16 }), e = earth(30, 96); e.position.set(-32, -14, -80); e.ball.rotation.y = -2.7; s.add(e); spaceRoad(s); const N = 1500, P = new T.InstancedMesh(new T.CylinderGeometry(.62, .42, .07, 22), mat(0xf6f7fb, { roughness: .3, emissive: 0xf6f7fb, emissiveIntensity: .38 }), N), M = new T.Matrix4(); const Q = []; for (let i = 0; i < N; i++) { const k = i % 5; Q.push([[-2.1, 0, -4], [-.7, 0, -5], [.8, 0, -4.2], [2.2, 0, -5], [0, 0, -6.4]][k].map((v, a) => a === 1 ? .1 + Math.floor(i / 5) * .085 : v + Math.sin(i * 3.1 + a) * .04)); } P.receiveShadow = false; P.frustumCulled = false; s.add(P);
    const tb = grp(box(4.6, .12, 1.3, mat(0xffffff), 0, .95, 0), box(4.5, .9, 1.2, mat(0xc2185b), 0, .46, 0)); for (let i = 0; i < 4; i++) { tb.add(cyl(.38, .3, .26, mat(0xf2b632, { metalness: .6, roughness: .3 }), -1.6 + i * 1.07, 1.14, 0, 24), sph(.33, mat([0xe8841a, 0xf3e3b0, 0x7a9a2e, 0xa8481a][i]), -1.6 + i * 1.07, 1.16, 0)); tb.children[tb.children.length - 1].scale.y = .45; } tb.position.z = .4; s.add(tb);
    const g = [0, 1, 2].map(i => { const p = person({ kurta: [0x3fae49, 0xf26a1b, 0x9c2fae][i], turban: [0xff5a7a, null, 0xffd84a][i], helmet: true, skin: i, belly: i === 1 ? .14 : .04 }); p.position.set(-1.5 + i * 1.5, 0, -.85); s.add(p); return p; });
    return { scene: s, big: [{ text: '100 x 3 x 32,033 DIN', at: 1.1, y: 300, size: 120, color: '#fff', end: 2.75 }, { count: { to: 9600000, dur: 1.2 }, at: 2.75, y: 300, size: 190 }, { text: 'PLATES', at: 3.0, y: 490, size: 150, color: '#fff' }],
      update(t, d) { const n = Math.floor(lerp(10, N, ease(t / (d * .9)))); P.count = n; for (let i = 0; i < n; i++) P.setMatrixAt(i, M.setPosition(...Q[i])); P.instanceMatrix.needsUpdate = true; g.forEach((p, i) => dance(p, i === 1 ? 'clap' : 'stand', t, i)); const p = ease((t - .9) / (d - 1.2)); look(cam, mix([1.6, 2.0, 6.4], [3, 6.5, 24], p), mix([0, 1.2, 0], [0, 10.5, -4], p), 52); } };
  },
  time({ cam }) {
    const s = spaceSet({ dir: [6, 12, -8], hemi: 1.3 }); const r = spaceRoad(s, -30, 240); const m = moon(24); m.position.set(0, 26, 150); m.rotation.y = 1; s.add(m); const b = baraat({ helmet: true }); s.add(b); const sun = sph(1, new T.MeshBasicMaterial({ color: 0xffd23a })); sun.castShadow = false; s.add(sun);
    return { scene: s, big: [{ count: { to: 87, dur: 1.5, post: ' SAAL' }, at: 1.0, y: 300, size: 220 }, { text: '8 MAHINE', at: 2.2, y: 510, size: 150, color: '#fff' }],
      update(t, d) { b.update(t * 1.5); b.position.z = t * 3; const a = t * 5; sun.position.set(Math.cos(a) * 26, 20 + Math.sin(a) * 24, 90); m.position.z = 150 - ease(t / d) * 45; look(cam, [lerp(-3, 2.4, t / d), 3.9, -10.2 + t * 3], [0, 6.2, 30], 55); } };
  },
  old({ cam }) {
    const s = spaceSet(); spaceRoad(s); const m = moon(20); m.position.set(-16, 26, -80); s.add(m); const mk = o => { const g = grp(), h = horse(true), p = person({ kurta: 0xfff0cf, pants: 0xb71c3b, turban: 0xd3174a, garland: true, helmet: true, skin: 2, ...o }); p.position.set(0, .78, -.05); g.add(h, p); g.p = p; g.h = h; s.add(g); return g; }; const y = mk({ sehra: true }), o = mk({ beard: 1.25, glasses: true });
    return { scene: s, big: [{ text: '28 SAAL', at: .35, y: 320, size: 200, end: 1.6 }, { count: { from: 28, to: 115, dur: .8, post: ' SAAL' }, at: 1.6, y: 320, size: 220 }],
      update(t, d) { const f = t > 1.6; y.visible = !f; o.visible = f; for (const g of [y, o]) { dance(g.p, 'ride', f ? t * .45 : t); g.h.step(f ? t * .4 : t); g.rotation.y = (f ? .35 : -.35) + .15 * t; } if (f) { o.p.J.up.rotation.x = .28; o.p.J.head.rotation.x = -.1; } look(cam, f ? mix([.4, 2.7, 5.2], [.3, 2.65, 4.2], (t - 1.6) / (d - 1.6)) : mix([1.2, 2, 7], [.6, 2.2, 6], t / 1.6), f ? [0, 2.2, 0] : [0, 1.75, 0], 50); return f && t < 1.85 ? .07 : 0; } };
  },
  away({ cam }) {
    const s = spaceSet({ dir: [-6, 14, 8], hemi: 1.0 }); const r = road(60, 6.6, { color: 0x4a4560 }); r.position.z = -60; s.add(r); const m = moon(10, 96); s.add(m); const b = baraat({ helmet: true, old: true }); b.position.z = -4.6; s.add(b); const ar = grp(box(.22, .22, 1, mat(0xff4f8b, { emissive: 0xff2f78, emissiveIntensity: .8 }), 0, 0, .5)); s.add(ar);
    const t1 = mesh(new T.ConeGeometry(.34, .6, 14), ar.children[0].material), t2 = mesh(new T.ConeGeometry(.34, .6, 14), ar.children[0].material); t1.rotation.x = Math.PI / 2; t2.rotation.x = -Math.PI / 2; s.add(t1, t2);
    return { scene: s, big: [{ text: '+4 CM HAR SAAL', at: .9, y: 310, size: 150, end: 3.7 }, { text: '3 METRE', at: 3.7, y: 300, size: 210 }, { text: 'AUR DOOR', at: 4.3, y: 495, size: 140, color: '#fff' }], notes: [{ text: 'Asli raftaar: 3.8 cm har saal', at: 1.2 }],
      update(t, d) { b.update(t * .7); const g = lerp(.35, 5.2, ease((t - 1) / (d - 1.6))); m.position.set(0, 1.2, 10 + g); m.rotation.y = 2; const ok = g > 1.5; ar.visible = t1.visible = t2.visible = ok; ar.position.set(3.6, .5, .45); ar.scale.z = Math.max(.1, g - .9); t1.position.set(3.6, .5, g - .3); t2.position.set(3.6, .5, .3); const p = t / d; look(cam, mix([21, 4.5, 5], [25, 6, 5], p), [0, 3.2, 2.2], 58); } };
  },
  onemore({ cam }) {
    const s = spaceSet(); spaceRoad(s); const m = moon(26); m.position.set(8, 26, -80); s.add(m); const b = baraat({ helmet: true, old: true, dancers: 9 }); s.add(b); const cf = confetti(300, 6); cf.position.y = .3; s.add(cf);
    return { scene: s, big: [{ text: 'EK GAANA', at: .3, y: 300, size: 200, pulse: true }, { text: 'AUR!', at: .5, y: 520, size: 240, color: '#ff5d9e', pulse: true }], update(t) { b.update(t * 1.3, 'bhangra'); cf.update(t); look(cam, [Math.sin(t * 2) * 1.6, 1.3, 9.3 - t * .5], [0, 1.9, 0], 54); return .025; } };
  },
  moon({ cam }) {
    const s = spaceSet({ dir: [-8, 13, 8], hemi: .75, area: 14 }); const m = moon(220, 160); m.position.set(0, -220, 0); m.material.emissiveIntensity = .12; m.receiveShadow = true; s.add(m); const e = earth(9); e.position.set(17, 25, -75); e.ball.rotation.y = -2.9; s.add(e);
    const q = i => ((Math.sin(i * 57.3) * 9999) % 1 + 1) % 1; for (let i = 0; i < 46; i++) { const a = q(i) * 6.28, d = 6 + q(i + 9) * 34, x = Math.cos(a) * d, z = Math.sin(a) * d - 8, r = .15 + q(i + 4) * .7; if (z > 3) continue; const y = Math.sqrt(220 * 220 - x * x - z * z) - 220; s.add(mesh(new T.DodecahedronGeometry(r), mat(0xa8a49c), x, y + r * .3, z)); if (i % 2) { const k = mesh(new T.TorusGeometry(r * 2.4, r * .5, 8, 26), mat(0xc4c0b6), x * 1.2, Math.sqrt(48400 - x * x * 1.44 - z * z) - 220, z); k.rotation.x = Math.PI / 2; k.scale.z = .5; s.add(k); } }
    const md = grp(); for (const [x, z] of [[1.5, 1.2], [-1.5, 1.2], [1.5, -1.2], [-1.5, -1.2]]) md.add(cyl(.09, .09, 3, mat(0xd91e36), x, 1.5, z)); const rf = mesh(new T.ConeGeometry(2.5, 1.2, 4), mat(0xe8467c), 0, 3.6, 0); rf.rotation.y = Math.PI / 4; md.add(rf); for (let i = -7; i <= 7; i++) md.add(sph(.11, mat(i % 2 ? 0xff8a00 : 0xffc21a), i * .22, 3.0 - .3 * Math.cos(i * .22), 1.3, 8)); md.position.set(-3.3, -.1, -5); s.add(md); const br = person({ kurta: 0xc2142f, woman: true, moustache: false, helmet: true, skin: 2, garland: true }); br.position.set(-3.3, 0, -4.4); s.add(br);
    const P = [0, 1, 2, 3, 4].map(i => { const p = i === 0 ? person({ kurta: 0xfff0cf, pants: 0xb71c3b, turban: 0xd3174a, beard: 1.2, garland: true, helmet: true, skin: 2 }) : person({ kurta: [0, 0x18a999, 0xf26a1b, 0x2f7de1, 0x9c2fae][i], turban: [0, 0xffb21c, 0xff5a7a, 0xffd84a, 0x23c4b2][i], beard: .5, helmet: true, skin: i }); p.position.set([0, -1.9, 1.9, 1.1, -.9][i], 0, [.8, -.4, -.3, -2.2, -2.4][i]); s.add(p); return p; });
    const Y = 2.4, TT = 3.4; // 0.4 m jump on Earth -> 2.4 m here
    return { scene: s, big: [{ text: 'GRAVITY: 1/6', at: 1.15, y: 300, size: 170, end: 2.75 }, { text: '6X OONCHA!', at: 2.75, y: 310, size: 200, pulse: true }],
      update(t, d) { dance(br, 'clap', t * .8); P.forEach((p, i) => { const u = ((t + .3 + i * .62) % TT) / TT, j = u < .82 ? u / .82 : 0, h = 4 * Y * j * (1 - j) * (i === 0 ? 1.1 : .85 + i * .05); dance(p, h > .06 ? 'jump' : 'bhangra', t, i); p.position.y = h; p.rotation.y = h > .06 ? j * 6.283 * (i % 2 ? 1 : -1) : 0; }); const p = t / d; look(cam, mix([1.6, 1.0, 8.8], [-.6, 1.5, 9.6], p), [-.1, 2.6, -1], 56); } };
  },
  end({ cam }) {
    const s = base(0x1a0614); s.add(stars(900)); lights(s, { dir: [3, 9, -12], sun: 3.8, hemi: 1.5, color: 0xffb35a, sky: 0xffd7a8, ground: 0x8a4a4a }); spaceRoad(s, -30, 260); const b = baraat({ helmet: true }); s.add(b);
    const sun = sph(34, new T.MeshBasicMaterial({ color: 0xffb21a }), 0, 34, 190, 64); sun.castShadow = false; s.add(sun); for (let i = 1; i <= 5; i++) { const g = new T.Mesh(new T.SphereGeometry(34 + i * 4, 48, 32), new T.MeshBasicMaterial({ color: 0xff7a1a, transparent: true, opacity: .13, blending: 2, depthWrite: false })); g.position.copy(sun.position); s.add(g); }
    return { scene: s, big: [{ text: 'SURAJ TAK?', at: .75, y: 300, size: 190 }, { text: '? ? ? SAAL', at: 1.6, y: 505, size: 160, color: '#fff', pulse: true }], notes: [{ text: 'Doori: 15 crore km. Jawaab comment mein likho', at: 1.7, size: 42, y: 1560 }], update(t, d) { b.update(t); b.position.z = t; look(cam, [lerp(2.6, -1.8, t / d), 3.5, -10 + t * .8], [0, 7.4, 30], 56); } };
  }
};
export function after(c, t, total) { // small Subscribe button near the end, then the channel handle
  const a = clamp((t - (total - 3.1)) * 4) * clamp((total - t) * 8); if (a <= 0) return; c.save(); c.globalAlpha = a; c.translate(540, 1740); const k = 1 + .05 * Math.sin(t * 9); c.scale(k, k); c.fillStyle = '#e8112d'; c.beginPath(); c.roundRect(-190, -48, 380, 96, 48); c.fill(); c.fillStyle = '#fff'; c.font = '46px PoppinsX'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('SUBSCRIBE', 0, 4); c.restore();
}
