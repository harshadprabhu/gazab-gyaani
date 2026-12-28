// Plays a 3D "what if" video: picks the scene for each moment, draws it, then draws big numbers and captions on top.
import { T, clamp, ease, lerp, loadLand } from 'kit';
import { loadCast } from './cast.js';
import { loadThings } from './things.js';
import { MODELS } from './sets.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const W = 1080, H = 1920, D = window.DATA, FPS = 30, S = D.script, VB = D.bounds.map(([a, b]) => [a + .3, b + .3]);
const ST = [0, ...VB.slice(1).map(b => b[0] - .12), D.total];
const gl = document.createElement('canvas'), out = document.getElementById('c'), c = out.getContext('2d');
const R = new T.WebGLRenderer({ canvas: gl, antialias: false, preserveDrawingBuffer: true });
window.R3 = R; R.setPixelRatio(1); R.setSize(W * D.q, H * D.q, false); out.width = W; out.height = H;
R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.toneMapping = T.NeutralToneMapping; R.toneMappingExposure = .92;
const sky = new T.PMREMGenerator(R).fromScene(new RoomEnvironment()).texture; // soft light from all around
const cam = new T.PerspectiveCamera(50, W / H, .1, 2500);
const back = (p, k = 1.9) => { p = clamp(p); const q = p - 1; return 1 + (k + 1) * q ** 3 + k * q ** 2; };
const indian = n => { n = String(Math.round(n)); if (n.length < 4) return n; const t = n.slice(-3); return n.slice(0, -3).replace(/\B(?=(\d{2})+$)/g, ',') + ',' + t; };
function text(s, x, y, size, font, fill, o = {}) {
  c.save(); c.translate(x, y); c.scale(o.s ?? 1, o.s ?? 1); c.globalAlpha = o.a ?? 1; c.font = `${size}px ${font}`; let z = size; while (c.measureText(s).width > W * .9) c.font = `${z -= 3}px ${font}`;
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.shadowColor = 'rgba(0,0,0,.55)'; c.shadowBlur = 18; c.shadowOffsetY = 7;
  c.lineWidth = z * .2; c.strokeStyle = o.stroke || '#240a2e'; c.strokeText(s, 0, 0); c.shadowColor = 'transparent'; c.fillStyle = fill; c.fillText(s, 0, 0); c.restore();
}
function overlay(k, t, sc) {
  const L = S.lines[k], tl = t - ST[k], g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, 'rgba(20,4,34,.42)'); g.addColorStop(.26, 'rgba(20,4,34,0)'); g.addColorStop(.7, 'rgba(20,4,34,0)'); g.addColorStop(1, 'rgba(20,4,34,.45)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  for (const b of sc.big || []) {
    const at = b.at || 0, end = b.end ?? 1e9; if (tl < at || tl > end) continue; const p = (tl - at) / .28, s = lerp(.35, 1, back(p)) * (b.pulse ? 1 + .04 * Math.sin(t * 22 * .5) : 1);
    let tx = b.text; if (b.count) { const q = clamp((tl - at) / (b.count.dur || 1.2)), v = lerp(b.count.from || 0, b.count.to, 1 - (1 - q) ** 3); tx = (b.count.pre || '') + (b.count.dec ? v.toFixed(b.count.dec) : indian(v)) + (b.count.post || ''); }
    text(tx, W / 2, b.y || 330, b.size || 170, 'Anton', b.color || '#ffc21a', { s, a: clamp(p * 3) });
  }
  for (const b of sc.notes || []) if (tl >= (b.at || 0) && tl <= (b.end ?? 1e9)) text(b.text, W / 2, b.y || 1640, b.size || 34, 'Poppins', 'rgba(255,255,255,.92)', { a: clamp((tl - (b.at || 0)) * 5) });
  // captions: pieces between | timed by their length
  const P = L.cap.split('|').map(s => s.trim()), n = P.reduce((a, s) => a + s.length + 3, 0), [a, b] = VB[k]; let u = a;
  for (const s of P) { const d = (s.length + 3) / n * (b - a); if (t >= u - .04 && (t < u + d - .04 || (s === P[P.length - 1] && t < b + .25))) text(s, W / 2, 1420, 76, 'PoppinsX', (D.said || []).some(x => x.line === k && x.who !== 'narrator' && t >= x.a + .24 && t < x.b + .36) ? '#ffe14d' : '#fff', { s: lerp(.8, 1, back((t - u + .04) / .16)) }); u += d; }
}
const glow = document.createElement('canvas'); glow.width = 270; glow.height = 480; const gc = glow.getContext('2d'); // soft glow around bright lights
function bloom() { gc.filter = 'contrast(2.6) brightness(.72) blur(7px)'; gc.drawImage(gl, 0, 0, 270, 480); c.save(); c.globalCompositeOperation = 'screen'; c.globalAlpha = .26; c.drawImage(glow, 0, 0, W, H); c.restore(); }
function pose(k, sc, t) { // one 3D picture: scene, then camera extras (hand-held drift, a push on each beat, a zoom at each cut)
  const tl = t - ST[k], dur = ST[k + 1] - ST[k]; cam.up.set(0, 1, 0); cam.fov = 50; const sh = sc.update(Math.max(0, tl), dur, t) || 0;
  const ph = (t * 1.75) % 1, quiet = S.lines[k].mute; if (!quiet) cam.fov *= 1 - .022 * Math.exp(-5 * ph); if (k) cam.fov *= 1 + .34 * (1 - ease(tl / .24)); if (k < S.lines.length - 1) cam.fov *= 1 - .16 * ease((tl - dur + .1) / .1);
  cam.rotateX(Math.sin(t * 1.7) * .004 + Math.sin(t * 3.1) * .002); cam.rotateZ(Math.sin(t * 1.3 + 1) * .009); if (sh) { cam.position.x += Math.sin(t * 71) * sh; cam.position.y += Math.sin(t * 57 + 1) * sh; }
  cam.updateProjectionMatrix(); R.render(sc.scene, cam);
}
function subscribe(t) { // small Subscribe button in the last seconds
  const a = clamp((t - (D.total - 3.1)) * 4) * clamp((D.total - t) * 8); if (a <= 0) return; c.save(); c.globalAlpha = a; c.translate(540, 1740); const k = 1 + .05 * Math.sin(t * 9); c.scale(k, k); c.fillStyle = '#e8112d'; c.beginPath(); c.roundRect(-190, -48, 380, 96, 48); c.fill(); c.fillStyle = '#fff'; c.font = '46px PoppinsX'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('SUBSCRIBE', 0, 4); c.restore();
}
// Matte things get a simpler material: it looks the same and draws nearly twice as fast without a graphics card.
const plain = s => s.traverse(o => { const a = o.material; if (!o.isMesh || o.isSkinnedMesh || !a.isMeshStandardMaterial || a.isMeshPhysicalMaterial || !(a.metalnessMap || (a.metalness < .3 && a.roughness >= .5)) || o.userData.live) return; if (a.opacity < 1) return;
  o.material = a.userData.plain ||= new T.MeshLambertMaterial({ map: a.map, color: a.color, emissive: a.emissive, emissiveMap: a.emissiveMap, emissiveIntensity: a.emissiveIntensity, side: a.side, vertexColors: a.vertexColors, transparent: a.transparent, alphaTest: a.alphaTest, fog: a.fog }); });
const SHIFT = D.sub === 1 ? [[0, 0]] : D.sub === 2 ? [[-.25, -.25], [.25, .25]] : [[-.33, -.1], [.05, .33], [.28, -.23]]; // tiny shifts between the moments of one frame smooth the edges
const built = {}; let mod;
function get(k) { const id = S.lines[k].id; if (!built[id]) { for (const x in built) { built[x].scene.traverse(o => { o.geometry?.dispose(); }); delete built[x]; } built[id] = (mod.scenes ? x => mod.scenes[id](x) : x => mod.makeScene(S.lines[k], x))({ dur: ST[k + 1] - ST[k], cam, voice: VB[k][0] - ST[k], said: (D.said || []).filter(x => x.line === k).map(x => ({ ...x, a: x.a + .3 - ST[k], b: x.b + .3 - ST[k] })) }); } if (!built[id].plain) { built[id].plain = true; plain(built[id].scene); } built[id].scene.environment ||= sky; built[id].scene.environmentIntensity = .38; return built[id]; }
window.renderAt = (t, quality = .93) => {
  let k = 0; while (k < S.lines.length - 1 && t >= ST[k + 1]) k++; const sc = get(k), tl = t - ST[k], dur = ST[k + 1] - ST[k];
  // motion blur: the frame is the average of D.sub moments inside half a frame's time
  for (let i = 0; i < D.sub; i++) { R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = i === 0; const j = SHIFT[i % SHIFT.length]; cam.setViewOffset(W, H, j[0], j[1], W, H); pose(k, sc, Math.min(t + i / D.sub * .5 / FPS, ST[k + 1] - .001)); c.globalAlpha = 1 / (i + 1); c.drawImage(gl, 0, 0, W, H); }
  c.globalAlpha = 1; bloom(); overlay(k, t, sc); subscribe(t);
  return out.toDataURL('image/jpeg', quality);
};
window.renderFrame = i => window.renderAt(i / FPS);
(async () => {
  for (const [n, f] of [['Anton', 'Anton.ttf'], ['PoppinsX', 'Poppins-ExtraBold.ttf'], ['Poppins', 'Poppins-SemiBold.ttf']]) { const x = new FontFace(n, `url(/fonts/${f})`); await x.load(); document.fonts.add(x); }
  await loadLand('/npm/world-atlas/land-110m.json'); await Promise.all([loadCast(), loadThings(MODELS)]); mod = await import(D.custom ? '/video/scene.js' : '/engine/stage.js'); window.READY = true;
})().catch(e => { window.FAILED = String(e.stack || e); });
