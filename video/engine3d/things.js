// Ready-made models (things/*.glb, free CC0 models, see people/README.md): thing(name, { h | l }) gives a copy of the asked height or length, standing on the ground, front towards +z.
import { T } from 'kit';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
const LIB = {}, TURN = {};
export const loader = () => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
export async function loadThings(names, base = '/engine/things/') { await Promise.all([...new Set(names)].filter(n => !LIB[n]).map(async n => { const g = (await loader().loadAsync(base + n + '.glb')).scene; g.traverse(x => { if (x.isMesh) { x.castShadow = x.receiveShadow = true; for (const m of [x.material].flat()) if (m.transparent) x.castShadow = false; } }); LIB[n] = g; })); }
export function thing(n, o = {}) {
  if (!LIB[n]) throw Error('Model not loaded: ' + n); const m = LIB[n].clone(true), g = new T.Group(), q = new T.Group(); q.add(m); m.rotation.y = o.turn ?? TURN[n] ?? 0; const b = new T.Box3().setFromObject(q), s = b.getSize(new T.Vector3()), c = b.getCenter(new T.Vector3()), k = o.h ? o.h / s.y : o.l ? o.l / s.z : o.w ? o.w / s.x : 1;
  q.position.set(-c.x * k, -b.min.y * k, -c.z * k); q.scale.setScalar(k); g.add(q); g.size = s.multiplyScalar(k); g.parts = {}; const wheels = [];
  m.traverse(x => { const p = x.name.replace(n + '_', ''); if (p && p !== x.name) g.parts[p] = x; }); for (const p in g.parts) if (/^wheel_[a-z0-9]+$/.test(p)) wheels.push(g.parts[p]);
  if (wheels.length) { const r = new T.Box3().setFromObject(wheels[0]).getSize(new T.Vector3()).y / 2 || .3, base = wheels.map(w => w.quaternion.clone()), a = new T.Quaternion(), ax = new T.Vector3(1, 0, 0); g.spin = d => wheels.forEach((w, i) => w.quaternion.copy(a.setFromAxisAngle(ax, d / r)).multiply(base[i])); }
  if (o.tint) m.traverse(x => { if (x.isMesh && /_body_pbr/.test(x.material.name)) { x.material = x.material.clone(); x.material.color.set(o.tint); } });
  if (o.paint) m.traverse(x => { if (x.isMesh && x.material.map && /_body_pbr/.test(x.material.name)) { x.material = x.material.clone(); x.material.map = repaint(n, x.material.map, o.paint); } });
  return g;
}

const DONE = {};
function repaint(n, map, col) { // gives the main colour of a model's picture another colour, keeping light and shade
  return DONE[n + col] ||= (() => {
    const i = map.image, c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0); const d = g.getImageData(0, 0, c.width, c.height), p = d.data, bins = new Float32Array(36), C = new T.Color(), h = {};
    const hue = k => { const r = p[k], a = p[k + 1], b = p[k + 2], mx = Math.max(r, a, b), mn = Math.min(r, a, b), D = mx - mn; if (D < 22) return -1; return ((mx === r ? (a - b) / D : mx === a ? 2 + (b - r) / D : 4 + (r - a) / D) * 60 + 360) % 360; };
    for (let k = 0; k < p.length; k += 64) { const u = hue(k); if (u >= 0) bins[Math.floor(u / 10)]++; } const top = bins.indexOf(Math.max(...bins)) * 10 + 5; const t = new T.Color(col).convertLinearToSRGB(); let sum = 0, cnt = 0;
    for (let k = 0; k < p.length; k += 64) { const u = hue(k); if (u >= 0 && Math.abs(((u - top + 540) % 360) - 180) < 24) { sum += Math.max(p[k], p[k + 1], p[k + 2]); cnt++; } } const ref = sum / Math.max(1, cnt);
    for (let k = 0; k < p.length; k += 4) { const u = hue(k); if (u >= 0 && Math.abs(((u - top + 540) % 360) - 180) < 28) { const v = Math.max(p[k], p[k + 1], p[k + 2]) / ref; p[k] = t.r * 255 * v; p[k + 1] = t.g * 255 * v; p[k + 2] = t.b * 255 * v; } }
    g.putImageData(d, 0, 0); const r = new T.CanvasTexture(c); r.colorSpace = map.colorSpace; r.flipY = map.flipY; r.wrapS = map.wrapS; r.wrapT = map.wrapT; r.channel = map.channel; r.offset.copy(map.offset); r.repeat.copy(map.repeat); return r;
  })();
}
