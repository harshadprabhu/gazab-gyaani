// Plays a 3D "what if" video: picks the scene for each moment, draws it, then draws big numbers and captions on top.
import { T, clamp, ease, lerp, loadLand, out as glide } from 'kit';
import { loadCast } from './cast.js';
import { loadThings } from './things.js';
import { MODELS } from './sets.js';
import { finish, studio } from './studio.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const W = 1080, H = 1920, D = window.DATA, FPS = D.fps || 30, S = D.script, VB = D.bounds.map(([a, b]) => [a + .3, b + .3]);
const capMemo = {};
function capTimes(k) { // each piece of the caption with its time; when several people speak in a line, everybody's words stay inside their own speaking time and change in the same picture as the camera (.1 s before the voice, `talks` in stage.js)
  if (capMemo[k]) return capMemo[k]; const L = S.lines[k], P = L.cap.split('|').map(s => s.trim()), len = s => s.length + 3, all = P.reduce((a, s) => a + len(s), 0), V = (D.said || []).filter(x => x.line === k), out = [];
  const groups = []; if (V.length > 1 && P.length >= V.length) { // where one voice ends: after the piece with . ! or ? nearest to that share of the spoken letters
    const H = V.map(x => 2 + [...x.text].reduce((a, c) => a + (/[\u0905-\u0939\u0958-\u095f0-9]/.test(c) ? 1 : /[\u093e-\u094c]/.test(c) ? .55 : 0), 0)), h = H.reduce((a, b) => a + b, 0), at = P.map((_, i) => P.slice(0, i + 1).reduce((a, s) => a + len(s), 0) / all); let from = 0, share = 0;
    V.forEach((x, i) => { share += H[i] / h; const last = P.length - (V.length - i); let best = last, far = 9; if (i < V.length - 1) for (let q = from; q <= last; q++) { const d = Math.abs(at[q] - share) + (/[.!?…]$/.test(P[q]) ? 0 : .3); if (d < far) { far = d; best = q; } } groups.push([P.slice(from, best + 1), x.a + .3, x.b + .3, x.who !== 'narrator']); from = best + 1; });
  } else groups.push([P, ...VB[k], V.length === 1 && V[0].who !== 'narrator']);
  groups.forEach(([Q, a, b, role], g) => { const n = Q.reduce((x, s) => x + len(s), 0), stop = groups[g + 1]?.[1] - b < .8 ? groups[g + 1][1] : 0; let u = a; Q.forEach((s, i) => { const d = len(s) / n * (b - a), last = i === Q.length - 1; out.push({ s, a: u, b: u + d, from: u - (i || !g ? .04 : .1), till: !last ? u + d - .04 : stop ? stop - .1 : u + d + .55, role }); u += d; }); });
  return capMemo[k] = out;
}
const ST = [0, ...VB.slice(1).map(b => b[0] - .12), D.total];
const gl = document.createElement('canvas'), out = document.getElementById('c'), c = out.getContext('2d');
const R = new T.WebGLRenderer({ canvas: gl, antialias: false, preserveDrawingBuffer: true });
window.R3 = R; R.setPixelRatio(1); R.setSize(W * D.q, H * D.q, false); out.width = W; out.height = H;
R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.toneMapping = T.NoToneMapping; const draw = studio(R, Math.round(W * D.q), Math.round(H * D.q));
const sky = new T.PMREMGenerator(R).fromScene(new RoomEnvironment()).texture; // soft light from all around
const cam = new T.PerspectiveCamera(50, W / H, .1, 2500);
const back = (p, k = 1.9) => { p = clamp(p); const q = p - 1; return 1 + (k + 1) * q ** 3 + k * q ** 2; };
const indian = n => { n = String(Math.round(n)); if (n.length < 4) return n; const t = n.slice(-3); return n.slice(0, -3).replace(/\B(?=(\d{2})+$)/g, ',') + ',' + t; };
function text(s, x, y, size, font, fill, o = {}) {
  c.save(); c.translate(x, y); c.scale(o.s ?? 1, o.s ?? 1); c.globalAlpha = o.a ?? 1; c.font = `${size}px ${font}`; let z = size; while (c.measureText(s).width > W * .9) c.font = `${z -= 3}px ${font}`;
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.shadowColor = 'rgba(0,0,0,.55)'; c.shadowBlur = 18; c.shadowOffsetY = 7;
  c.lineWidth = z * .2; c.strokeStyle = o.stroke || '#240a2e'; c.strokeText(s, 0, 0); c.shadowColor = 'transparent'; c.fillStyle = fill; c.fillText(s, 0, 0); c.restore();
}
function words(s, p, sc, role) { // one caption: the word being spoken is lit and a little bigger
  let z = 80; c.save(); c.font = `${z}px PoppinsX`; while (c.measureText(s).width * 1.06 > W * .88) c.font = `${z -= 2}px PoppinsX`; const L = s.split(' '), gap = c.measureText(' ').width * 1.55 + 4, w = L.map(x => c.measureText(x).width), n = L.reduce((a, x) => a + x.length + 1, 0); let x = -(w.reduce((a, b) => a + b, 0) + gap * (L.length - 1)) / 2, q = 0;
  c.translate(W / 2, 1420); c.scale(sc, sc); c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; const spots = L.map((v, i) => { const a = q / n, b = (q += v.length + 1) / n, o = { v, x: x + w[i] / 2, on: ease((p - a) * 14) * (1 - ease((p - b) * 14)) }; x += w[i] + gap; return o; });
  for (const pass of [0, 1]) for (const o of spots) { c.save(); c.translate(o.x, -4 * o.on); const k = 1 + .07 * o.on; c.scale(k, k); if (!pass) { c.shadowColor = 'rgba(0,0,0,.5)'; c.shadowBlur = 16; c.shadowOffsetY = 6; c.lineWidth = z * .2; c.strokeStyle = '#1d0826'; c.strokeText(o.v, 0, 0); } else { c.fillStyle = '#fff'; c.fillText(o.v, 0, 0); if (o.on > .01) { c.globalAlpha = o.on; c.fillStyle = role ? '#ffa02e' : '#ffe02e'; c.fillText(o.v, 0, 0); } } c.restore(); }
  c.restore();
}
function overlay(k, t, sc) {
  const L = S.lines[k], tl = t - ST[k], g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, 'rgba(20,4,34,.26)'); g.addColorStop(.26, 'rgba(20,4,34,0)'); g.addColorStop(.7, 'rgba(20,4,34,0)'); g.addColorStop(1, 'rgba(20,4,34,.3)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  for (const b of sc.big || []) {
    const at = b.at || 0, end = b.end ?? 1e9; if (tl < at || tl > end) continue; const p = (tl - at) / .28, s = lerp(.35, 1, back(p)) * (b.pulse ? 1 + .04 * Math.sin(t * 22 * .5) : 1);
    let tx = b.text; if (b.count) { const q = clamp((tl - at) / (b.count.dur || 1.2)), v = lerp(b.count.from || 0, b.count.to, 1 - (1 - q) ** 3); tx = (b.count.pre || '') + (b.count.dec ? v.toFixed(b.count.dec) : indian(v)) + (b.count.post || ''); }
    text(tx, W / 2, b.y || 330, b.size || 170, 'Anton', b.color || '#ffc21a', { s, a: clamp(p * 3) });
  }
  for (const b of sc.notes || []) if (tl >= (b.at || 0) && tl <= (b.end ?? 1e9)) text(b.text, W / 2, b.y || 1640, b.size || 34, 'Poppins', 'rgba(255,255,255,.92)', { a: clamp((tl - (b.at || 0)) * 5) });
  // captions: pieces between | timed by their length
  for (const { s, a, b, from, till, role } of capTimes(k)) if (t >= from && t < till) words(s, clamp((t - a) / (b - a)), lerp(.9, 1, ease((t - a + .04) / .18)), role);
}
const glow = document.createElement('canvas'); glow.width = 270; glow.height = 480; const gc = glow.getContext('2d'); // soft glow around bright lights
function bloom() { gc.filter = 'contrast(2.8) brightness(.62) blur(7px)'; gc.drawImage(gl, 0, 0, 270, 480); c.save(); c.globalCompositeOperation = 'screen'; c.globalAlpha = .06; c.drawImage(glow, 0, 0, W, H); c.restore(); }
function pose(k, sc, t) { // one 3D picture: scene, then camera extras (hand-held drift, a push on each beat, a zoom at each cut)
  const tl = t - ST[k], dur = ST[k + 1] - ST[k]; cam.up.set(0, 1, 0); cam.fov = 50; const sh = sc.update(Math.max(0, tl), dur, t) || 0;
  if (k && !S.lines[k].scene?.match) cam.fov *= 1 + .07 * (1 - glide(tl / .5)); // a soft settle after each cut
  const pu = S.lines[k].scene?.punch; if (pu !== undefined) { const w = (D.said || []).filter(x => x.line === k)[pu]; if (w) { const x = (tl + ST[k] - (w.a + .3 + (w.b - w.a) * .45)) / .2; if (x > 0) cam.fov *= 1 - .15 * (x < 1 ? 1.1 * x * x * (3 - 2 * x) : 1 + .1 * Math.exp(-(x - 1) * 2.2)); } } // "punch": the camera jumps closer in six pictures on the joke and settles back a little
  cam.rotateX(Math.sin(t * .9) * .002 + Math.sin(t * .37 + 2) * .003); cam.rotateY(Math.sin(t * .53) * .003); cam.rotateZ(Math.sin(t * .47 + 1) * .003); if (sh && tl < .7) { const q = sh * (1 - tl / .7) ** 2; cam.position.x += Math.sin(tl * 26) * q; cam.position.y += Math.sin(tl * 21 + 1) * q; } // one short, soft shake: a long, fast one doubles every edge
  cam.updateProjectionMatrix(); draw(sc.scene, cam, sc.focus?.[0] ?? cam.position.distanceTo(new T.Vector3(0, 1.4, 0)), sc.focus?.[1] ?? 3);
}
const BUTTONS = [['SUBSCRIBE', '#ff0033', '#d4002a', 'yt'], ['FOLLOW', '#f58529', '#c13584', 'ig'], ['FOLLOW', '#1f8bff', '#0a5fd8', 'fb']];
function askFollow(t, k) { // the short ending: three big buttons that pop in one after the other and get "pressed"
  const tl = t - ST[k]; BUTTONS.filter(b => !S.only || b[3] === S.only).forEach(([s, a, b, who], i) => { const p = (tl - .12 - i * .22) / .3; if (p <= 0) return; const press = 1 - .09 * Math.max(0, Math.sin((tl - 1.1 - i * .35) * 5)) * (tl > 1.1 + i * .35 ? 1 : 0), z = lerp(.3, 1, back(p)) * press; c.save(); c.globalAlpha = clamp(p * 3); c.translate(W / 2, 285 + i * 132); c.scale(z, z); const g = c.createLinearGradient(-270, 0, 270, 0); g.addColorStop(0, a); g.addColorStop(1, b); c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = 22; c.shadowOffsetY = 9; c.fillStyle = g; c.beginPath(); c.roundRect(-270, -56, 540, 112, 56); c.fill(); c.shadowColor = 'transparent'; c.lineWidth = 6; c.strokeStyle = '#fff'; c.stroke();
    c.save(); c.translate(-196, 0); c.fillStyle = '#fff'; c.strokeStyle = '#fff'; if (who === 'yt') { c.beginPath(); c.roundRect(-40, -28, 80, 56, 16); c.fill(); c.fillStyle = a; c.beginPath(); c.moveTo(-11, -15); c.lineTo(17, 0); c.lineTo(-11, 15); c.fill(); } else if (who === 'ig') { c.lineWidth = 7; c.beginPath(); c.roundRect(-30, -30, 60, 60, 17); c.stroke(); c.beginPath(); c.arc(0, 0, 13, 0, 7); c.stroke(); c.beginPath(); c.arc(17, -17, 4.5, 0, 7); c.fill(); } else { c.beginPath(); c.arc(0, 0, 33, 0, 7); c.fill(); c.fillStyle = b; c.font = '62px PoppinsX'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('f', 1, 6); } c.restore();
    c.fillStyle = '#fff'; c.font = '62px PoppinsX'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, 42, 5); c.restore(); });
}
function subscribe(t) { if (S.style === 'outro') return; // small Subscribe button in the last seconds
  const a = clamp((t - (D.total - 3.1)) * 4) * clamp((D.total - t) * 8); if (a <= 0) return; c.save(); c.globalAlpha = a; c.translate(540, 1740); const k = 1 + .05 * Math.sin(t * 9); c.scale(k, k); c.fillStyle = '#e8112d'; c.beginPath(); c.roundRect(-190, -48, 380, 96, 48); c.fill(); c.fillStyle = '#fff'; c.font = '46px PoppinsX'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('SUBSCRIBE', 0, 4); c.restore();
}
const SHIFT = D.sub === 1 ? [[0, 0]] : D.sub === 2 ? [[-.25, -.25], [.25, .25]] : [[-.33, -.1], [.05, .33], [.28, -.23]]; // tiny shifts between the moments of one frame smooth the edges
const built = {}; let mod;
function get(k) { const id = S.lines[k].id; if (!built[id]) { for (const x in built) { built[x].scene.traverse(o => { o.geometry?.dispose(); }); delete built[x]; } built[id] = (mod.scenes ? x => mod.scenes[id](x) : x => mod.makeScene(S.lines[k], x))({ dur: ST[k + 1] - ST[k], cam, voice: VB[k][0] - ST[k], said: (D.said || []).filter(x => x.line === k).map(x => ({ ...x, a: x.a + .3 - ST[k], b: x.b + .3 - ST[k] })) }); } if (!built[id].plain) { built[id].plain = true; finish(built[id].scene); } built[id].scene.environment ||= sky; built[id].scene.environmentIntensity = built[id].scene.dark ? .13 : .5; return built[id]; }
window.renderAt = (t, quality = .93) => {
  let k = 0; while (k < S.lines.length - 1 && t >= ST[k + 1]) k++; const seen = built[S.lines[k].id], sc = get(k), tl = t - ST[k], dur = ST[k + 1] - ST[k];
  if (!seen) for (let u = 0; u < tl - .05; u += .05) sc.update(u, dur, ST[k] + u); // a part of the video that starts in the middle of a scene: play it up to here first, so nobody jumps
  // motion blur: the frame is the average of D.sub moments inside half a frame's time
  sc.cut = t - ST[k]; for (let i = 0; i < D.sub; i++) { R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = i === 0; const j = SHIFT[i % SHIFT.length]; cam.setViewOffset(W, H, j[0], j[1], W, H); pose(k, sc, Math.min(t + i / D.sub * .5 / FPS, ST[k + 1] - .001)); c.globalAlpha = 1 / (i + 1); c.drawImage(gl, 0, 0, W, H); }
  c.globalAlpha = 1; bloom(); overlay(k, t, sc); if (S.style === 'outro') askFollow(t, k); subscribe(t);
  return out.toDataURL('image/jpeg', quality);
};
window.renderFrame = i => window.renderAt(i / FPS);
(async () => {
  for (const [n, f] of [['Anton', 'Anton.ttf'], ['PoppinsX', 'Poppins-ExtraBold.ttf'], ['Poppins', 'Poppins-SemiBold.ttf']]) { const x = new FontFace(n, `url(/fonts/${f})`); await x.load(); document.fonts.add(x); }
  await loadLand('/npm/world-atlas/land-110m.json'); await Promise.all([loadCast(), loadThings(MODELS)]); mod = await import(D.custom ? '/video/scene.js' : '/engine/stage.js'); window.READY = true;
})().catch(e => { window.FAILED = String(e.stack || e); });
