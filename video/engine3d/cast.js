// The actors: rigged cartoon people (people/*.glb) moved by hand-made and motion-captured clips (people/motions.*).
// actor bodies: body(name, look); movement: act(p, kind, t, ph, talk). Licences: people/README.md
import { T, mat, mesh, sph, cyl, box, grp, clamp, ease, lerp, person as plain, dance, useCast } from 'kit';
import { loader } from './things.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), UP = V(0, 1, 0);
// Where each face has its features, in centimetres from the head bone: mouth [x, y, half width], eyes [left x, right x, y, half width, half height], skin colour, bindi height
export const FACE = {
  'man-in-t-shirt': { m: [0, 5.3, 2.6], e: [-3.4, 3.4, 13.3, 1.6, .9], s: 0x9c6846 }, 'woman-in-sweater': { m: [.3, 4.2, 3], e: [-3.2, 3.6, 10.1, 1.8, 1.15], s: 0xac7652, b: 13.4 },
  'teen-girl': { m: [.3, 3.4, 2.7], e: [-2.9, 3.4, 9.5, 1.6, .95], s: 0xb07a56, b: 12.2 }, chef: { m: [0, -.2, 3.6], e: [-3.9, 3.9, 8.5, 1.9, 1.5], s: 0xa87452 },
  'police-officer': { m: [-.1, -.1, 3.1], e: [-3.7, 3.5, 7.5, 1.7, 1.2], s: 0x9e6a48 }, businessman: { m: [0, -1.1, 2.7], e: [-3, 3.1, 6, 1.7, 1], s: 0xa06c4a },
  mechanic: { m: [0, 6.3, 2.5], e: [-3.3, 3.3, 14.2, 1.7, .85], s: 0x966444 }, teacher: { m: [.2, 6.4, 3.8], e: [-3.8, 4.3, 14.5, 1.7, 1], s: 0xb07a56 },
  'elderly-man': { m: [0, 3.7, 3], e: [-5.9, 6, 12.8, 2.2, 1.7], s: 0xa87452, draw: 1 }, 'elderly-woman': { m: [.2, 3.1, 3.1], e: [-3, 3.6, 9.4, 1.5, .85], s: 0xb27c5a, b: 12.6 },
  scientist: { m: [.2, 4.5, 3.1], e: [-3.5, 3.5, 11.7, 1.6, 1], s: 0xa67250, b: 15 }, child: { m: [0, 2.1, 3], e: [-4.6, 5, 8.8, 2.6, 2.1], s: 0xb47e5a },
  'teen-character': { m: [0, 3.2, 2.5], e: [-3.6, 3.5, 9.6, 1.8, 1.1], s: 0xaa7450 }, woman: { m: [.1, -1.8, 2.9], e: [-3.9, 3.9, 4.9, 2.2, 1.6], s: 0xb27c5a, b: 9 },
  man: { m: [.2, -1.7, 2.6], e: [-3, 3, 4.8, 1.6, .95], s: 0xa4704e }, 'farmer-woman': { m: [0, 5.6, 2.8], e: [-3.9, 3.9, 12, 2.1, 1.5], s: 0xaa7654, b: 15.6 }
};
const BONE = { pelvis: 'Hips', spine_01: 'Spine02', spine_02: 'Spine01', spine_03: 'Spine', neck_01: 'neck', Head: 'Head', clavicle_l: 'LeftShoulder', upperarm_l: 'LeftArm', lowerarm_l: 'LeftForeArm', hand_l: 'LeftHand', clavicle_r: 'RightShoulder', upperarm_r: 'RightArm', lowerarm_r: 'RightForeArm', hand_r: 'RightHand', thigh_l: 'LeftUpLeg', calf_l: 'LeftLeg', foot_l: 'LeftFoot', ball_l: 'LeftToeBase', thigh_r: 'RightUpLeg', calf_r: 'RightLeg', foot_r: 'RightFoot', ball_r: 'RightToeBase' };
const NEXT = { upperarm_l: 'lowerarm_l', lowerarm_l: 'hand_l', upperarm_r: 'lowerarm_r', lowerarm_r: 'hand_r', thigh_l: 'calf_l', calf_l: 'foot_l', thigh_r: 'calf_r', calf_r: 'foot_r' }; // bones whose direction is matched
let M, D, B, dirs; const LIB = {};
export async function loadCast(names = Object.keys(FACE), base = '/engine/people/') {
  M = await (await fetch(base + 'motions.json')).json(); D = new Int16Array(await (await fetch(base + 'motions.bin')).arrayBuffer()); B = M.bones;
  dirs = B.map(b => NEXT[b] ? V(...M.dir[b]) : null);
  await Promise.all(names.map(async n => { const g = await loader().loadAsync(base + n + '.glb'); g.scene.updateMatrixWorld(true); LIB[n] = g.scene; parts(g.scene); }));
  useCast({ person: dressed, act });
}

// Which part of the body each point belongs to, so that skin and clothes can get their own colours
const HEM = { 'woman-in-sweater': .475, 'teen-character': .485, 'man-in-t-shirt': .505, man: .49, businessman: .455, 'elderly-woman': .455, woman: .5, 'teen-girl': .49, mechanic: .3 }; // where the shirt ends, 1 = top of the head
function parts(s) {
  s.traverse(x => { if (!x.isSkinnedMesh || x.geometry.attributes.aR) return; const G = x.geometry, I = G.attributes.skinIndex, W = G.attributes.skinWeight, n = I.count, A = new Float32Array(n * 3), k = x.skeleton.bones.map(b => /Head|neck|Hand|head/.test(b.name) ? 0 : /Leg|Hips/.test(b.name) ? 2 : /Foot|Toe/.test(b.name) ? 3 : 1);
    const v = V(), Y = new Float32Array(n); let hi = 0; for (let i = 0; i < n; i++) { v.fromBufferAttribute(G.attributes.position, i); x.applyBoneTransform(i, v); Y[i] = v.applyMatrix4(x.matrixWorld).y; hi = Math.max(hi, Y[i]); }
    for (let i = 0; i < n; i++) { let arm = 0; for (let j = 0; j < 4; j++) { const b = I.getComponent(i, j), w = W.getComponent(i, j); if (k[b] === 0) A[i * 3] += w; else if (k[b] < 3) A[i * 3 + 1] += w; if (/Arm|Shoulder/.test(x.skeleton.bones[b].name)) arm += w; } A[i * 3 + 2] = Y[i] / hi + (arm > .3 ? 1 : 0); } G.setAttribute('aR', new T.BufferAttribute(A, 3)); });
}

// ---------- the face: mouth, eyelids, brows and bindi are drawn on the skin itself ----------
const HEAD = `
attribute vec3 aR; varying vec3 vA; uniform mat4 fB, fI; uniform vec4 fM; uniform vec4 fE; uniform float fH; uniform vec4 fS; uniform vec3 fV; varying vec3 vR;`; // fM: x, y, half width, open; fE: left x, right x, y, half width; fS: blink, brow, wide, smile
function face(m, U) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>' + HEAD).replace('#include <begin_vertex>', `#include <begin_vertex>
      vA = aR; vR = (fB * vec4(position, 1.)).xyz; if (vR.z > 1. && vR.y > fM.y - 9. && vR.y < fE.z + 9.) { vec3 d = vec3(0.); float front = smoothstep(1., 5., vR.z);
        float jaw = smoothstep(fM.y + .15, fM.y - .7, vR.y) * smoothstep(fM.y - 9., fM.y - 4., vR.y) * exp(-pow((vR.x - fM.x) / (fM.z * 2.1), 2.)); d.y -= jaw * fM.w * fM.z * .42; d.z -= jaw * fM.w * .25;
        float cor = exp(-pow((abs(vR.x - fM.x) - fM.z) / 1.1, 2.) - pow((vR.y - fM.y) / 1.2, 2.)); d.y += cor * fS.w * .7; d.x += sign(vR.x - fM.x) * cor * (abs(fS.w) * .25 + fV.x * .5); d.z += exp(-pow((vR.x - fM.x) / (fM.z * .9), 2.) - pow((vR.y - fM.y) / 1.5, 2.)) * max(-fV.x, 0.) * .55;
        for (int i = 0; i < 2; i++) { vec2 c = vec2(i == 0 ? fE.x : fE.y, fE.z), q = vR.xy - c; float g = exp(-dot(q / vec2(fE.w * 1.5, fH * 1.9), q / vec2(fE.w * 1.5, fH * 1.9))); d.xy += q * g * fS.z * .32;
          float up = q.y - fH * 2.1, b = exp(-pow(q.x / (fE.w * 1.5), 2.) - pow(up / 1.7, 2.)); float inner = i == 0 ? q.x : -q.x; d.y += b * (max(fS.y, 0.) * 1.0 + min(fS.y, 0.) * (.45 + .4 * inner / fE.w)); }
        transformed += (fI * vec4(d * front, 0.)).xyz; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 fM, fE, fS; uniform float fH, fBi, fD; uniform vec3 fC, fV, cS, cB; uniform vec4 cT, cL, cH; uniform float cN; varying vec3 vR, vA;').replace('#include <map_fragment>', `#include <map_fragment>
      { vec3 k = diffuseColor.rgb; float hi = max(k.r, max(k.g, k.b)), lo = min(k.r, min(k.g, k.b)), sa = (hi - lo) / max(hi, 1e-4), hu = (k.g - k.b) / max(hi - lo, 1e-4), li = dot(k, vec3(.25, .65, .1));
        float sk = step(k.g, k.r) * step(k.b, k.g + .02) * smoothstep(.10, .2, hu) * smoothstep(.62, .5, hu) * smoothstep(.36, .46, sa) * smoothstep(.95, .88, sa) * smoothstep(.055, .10, hi); sk *= mix(cB.x, 1., smoothstep(.35, .6, vA.x));
        vec3 q = k; float pale = smoothstep(.22, .12, sa) * smoothstep(.35, .5, li) * cB.y;
        if (cT.a > 0.) q = mix(q, cT.rgb * clamp(li / cT.a, 0., 1.9), mix(1., smoothstep(.62, .74, sa) * smoothstep(.07, .11, li), cN) * max(smoothstep(.4, .6, vA.y) * smoothstep(cB.z - .002, cB.z + .002, vA.z), smoothstep(.3, .5, vA.x) * smoothstep(.74, .82, sa) * smoothstep(.3, .4, hu) * smoothstep(.16, .24, li)) * (1. - sk * (1. - smoothstep(.74, .82, sa) * smoothstep(.16, .24, li))) * (1. - pale));
        if (cL.a > 0.) q = mix(q, cL.rgb * clamp(li / cL.a, 0., 1.9), smoothstep(.4, .6, vA.y) * smoothstep(cB.z + .002, cB.z - .002, vA.z) * (1. - sk) * (1. - pale));
        if (cH.a > 0.) q = mix(q, cH.rgb * min(1.25, .35 + li / cH.a), max(smoothstep(.5, .7, vA.x), cN * smoothstep(.72, .74, vA.z) * step(vA.z, .99) * smoothstep(.16, .10, li)) * (1. - sk) * smoothstep(.20, .13, li)); // hair and beard
        diffuseColor.rgb = mix(q, k * cS, sk); }
      if (vR.z > 2.) { vec3 k = diffuseColor.rgb;
        if (fD > .5) for (int i = 0; i < 2; i++) { vec2 q = (vR.xy - vec2(i == 0 ? fE.x : fE.y, fE.z)) / vec2(fE.w, fH); float r = length(q); k = mix(k, vec3(.93), smoothstep(1.04, .96, r)); k = mix(k, k * mix(.62, 1., smoothstep(1., .35, q.y + .1)), smoothstep(1.02, .98, r)); vec2 p = vR.xy - vec2((i == 0 ? fE.x + .14 : fE.y - .14) + fV.y * fE.w * .42, fE.z - .06 * fH + fV.z * fH * .4); float o = length(p) / (min(fH, fE.w * .8) * 1.12); if (r < 1.) { k = mix(k, vec3(.13, .06, .03), smoothstep(.68, .6, o)); k = mix(k, vec3(.005), smoothstep(.36, .3, o)); k = mix(k, vec3(1.), smoothstep(.24, .17, length((vR.xy - vec2(i == 0 ? fE.x : fE.y, fE.z)) / fH - vec2(.3 + fV.y * .2, .3)))); } float lash = smoothstep(.13, .03, abs(r - 1.03)) * smoothstep(-.15, .35, q.y); k = mix(k, vec3(.025, .012, .01), lash); }
        for (int i = 0; i < 2; i++) { vec2 q = (vR.xy - vec2(i == 0 ? fE.x : fE.y, fE.z)) / vec2(fE.w * 1.12, fH * 1.25); float in1 = smoothstep(1.06, .92, length(q)), lid = mix(.52 + .5 * clamp(fS.z, 0., 1.) - .3 * clamp(-fS.z, 0., 1.), -.72, fS.x) + .22 * (1. - q.x * q.x) * (1. - 2. * fS.x) ; float cover = smoothstep(lid - .06, lid + .06, q.y); k = mix(k, fC * (.86 + .14 * q.y), in1 * cover); float ln = smoothstep(.17, .05, abs(q.y - lid)) * smoothstep(1.05, .9, abs(q.x)) ; k = mix(k, vec3(.02, .012, .01), ln * step(length(q), 1.1)); }
        float op = fM.w; if (op > .03) { float hw = fM.z * (.98 - .2 * op) * (1. + .3 * fV.x), hh = fM.z * .62 * op * (1. - .22 * fV.x); vec2 q = vec2((vR.x - fM.x) / hw, (vR.y - fM.y + hh * .55) / hh); q.y += .28 * (q.x * q.x - .35) * -1.; float r = length(vec2(q.x, q.y)); float aa = .1 / max(op, .15);
          float in2 = smoothstep(1. + aa * .5, 1. - aa * .5, r); vec3 mo = mix(vec3(.10, .012, .018), vec3(.20, .03, .035), smoothstep(-.2, .7, q.y)); float to = smoothstep(1., .82, length(vec2(q.x / .62, (q.y + .86) / .55))); mo = mix(mo, vec3(.62, .14, .15), to);
          float te = smoothstep(.50, .57, q.y + .12 * q.x * q.x) * smoothstep(.9, .82, abs(q.x)); mo = mix(mo, vec3(.80, .76, .70), te); float lip = smoothstep(1. + .42, 1.06, r); k = mix(k, mix(k, vec3(.40, .10, .09), .55), lip * smoothstep(.03, .2, op)); k = mix(k, mo, in2); }
        if (fBi > -50.) { float r = length(vec2(vR.x - (fE.x + fE.y) * .5, vR.y - fBi)); k = mix(k, vec3(.55, .008, .02), smoothstep(.48, .4, r)); }
        diffuseColor.rgb = k; }`);
  };
  m.customProgramCacheKey = () => 'gg-face';
}
export function body(n, o = {}) {
  const src = LIB[n]; if (!src) throw Error('No such person: ' + n); const p = new T.Group(), in1 = new T.Group(), mdl = clone(src), b = {}, F = FACE[n]; in1.add(mdl); p.add(in1); mdl.updateMatrixWorld(true);
  mdl.traverse(x => { if (x.isBone) b[x.name] = x; }); const bones = B.map(k => b[BONE[k]]), rest = bones.map(k => k.getWorldQuaternion(Q())), pos = bones.map(k => k.getWorldPosition(V())), box3 = new T.Box3(); let mesh;
  mdl.traverse(x => { if (x.isSkinnedMesh) { mesh = x; x.frustumCulled = false; x.castShadow = x.receiveShadow = true; } });
  const hi = mesh.skeleton.bones.indexOf(b.Head), hp = b.Head.getWorldPosition(V()), cm = new T.Matrix4().makeScale(100, 100, 100).multiply(new T.Matrix4().makeTranslation(-hp.x, -hp.y, -hp.z)).multiply(b.Head.matrixWorld).multiply(mesh.skeleton.boneInverses[hi]);
  const U = { fB: { value: cm }, fI: { value: cm.clone().invert() }, fM: { value: new T.Vector4(...F.m, 0) }, fE: { value: new T.Vector4(...F.e.slice(0, 4)) }, fH: { value: F.e[4] }, fS: { value: new T.Vector4() }, fV: { value: new T.Vector3() }, fC: { value: new T.Color(F.s) }, fBi: { value: o.bindi === false || !F.b ? -99 : F.b }, fD: { value: F.draw ?? 1 }, cS: { value: new T.Vector3(1, 1, 1) }, cB: { value: new T.Vector3(o.bare === false ? 0 : 1, o.white === false ? 0 : 1, HEM[n] || .48) }, cT: { value: new T.Vector4(0, 0, 0, 0) }, cL: { value: new T.Vector4(0, 0, 0, 0) }, cH: { value: new T.Vector4(0, 0, 0, 0) }, cN: { value: o.only ? 1 : 0 } }; // only: just the bright cloth gets the new colour, not long hair lying on it
  if (o.skin) { const a = new T.Color(F.s), c = new T.Color(o.skin); U.cS.value.set(c.r / a.r, c.g / a.g, c.b / a.b); U.fC.value.copy(c); }
  for (const [u, v] of [[U.cT, o.top], [U.cL, o.low], [U.cH, o.hair]]) if (v) { const c = new T.Color(v[0]); u.value.set(c.r, c.g, c.b, v[1]); } // [colour, how bright the old cloth is]
  const m = mesh.material = mesh.material.clone(); m.metalness = Math.min(m.metalness, .1); m.envMapIntensity = .6; face(m, U);
  // hats sit on a head group: 1 unit there = the old head size (radius .25)
  const top = o.headTop ?? hp.y + .115, head = new T.Group(); const hold = new T.Group(); b.Head.add(hold); const wq = b.Head.getWorldQuaternion(Q()), ws = b.Head.getWorldScale(V()); hold.quaternion.copy(wq).invert(); hold.scale.setScalar(1 / ws.x); hold.add(head); head.position.set(0, (F.e[2] + .5) / 100, .0); head.scale.setScalar(.42);
  const up = new T.Group(), hu = new T.Group(); b.Spine.add(hu); hu.quaternion.copy(b.Spine.getWorldQuaternion(Q())).invert(); hu.scale.setScalar(1 / b.Spine.getWorldScale(V()).x); hu.add(up); up.position.y = -.33;
  const big = o.head ?? 1.22; b.Head.scale.multiplyScalar(big); if (o.shape) b.Head.scale.multiply(V(...o.shape)); if (o.belly) { b.Spine02?.scale.set(1 + o.belly, 1, 1 + o.belly * 2); }
  const legs = pos[B.indexOf('foot_l')].y; p.scale.set(1.08 * (o.tall || 1) * (o.wide || 1), 1.08 * (o.tall || 1), 1.08 * (o.tall || 1) * (o.wide || 1)); p.rig = { n, b, bones, rest, pos, U, U0: { ...F }, par: bones.map(k => k.parent), ankle: legs, root: b.Hips.parent, rootInv: b.Hips.parent.matrixWorld.clone().invert(), rq: b.Hips.parent.getWorldQuaternion(Q()), hipY: pos[0].y };
  const al = set => B.map((k, i) => { const j = B.indexOf(NEXT[k]); if (j < 0 || !set[i]) return Q(); return Q().setFromUnitVectors(pos[j].clone().sub(pos[i]).normalize(), set[i]); }); p.rig.align = { clip: al(dirs), old: al(B.map(k => NEXT[k] ? V(0, -1, 0) : null)) };
  p.J = { head, up }; p.o = o; p.seed = o.seed ?? .37; p.inner = in1; return p;
}

// ---------- movement ----------
const smooth = x => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const frame = (c, x) => { const n = c.n, f = c.loop ? ((x % (n - 1)) + (n - 1)) % (n - 1) : clamp(x, 0, n - 1.001), i = Math.floor(f); return [c.at + i * W, c.at + Math.min(n - 1, i + 1) * W, f - i]; }; const W = 22 * 4 + 3, qa = Q(), qb = Q();
function clip(p, name, t, out) { // -> world rotation of every bone, plus where the hips are
  const c = M.clips[name], [a, b, k] = frame(c, t * 30), R = p.rig; for (let i = 0; i < B.length; i++) { qa.fromArray(D, a + i * 4).normalize(); qb.fromArray(D, b + i * 4).normalize(); out.q[i].copy(qa.slerp(qb, k)).multiply(R.align.clip[i]).multiply(R.rest[i]); }
  out.h.set(0, 1, 2).set(...[0, 1, 2].map(i => lerp(D[a + 88 + i], D[b + 88 + i], k) / 8000 * R.hipY)); out.ground = false; return out;
}
const DUMMY = {}; const dq = k => k.getWorldQuaternion(Q());
function routine(p, kind, t, ph, out) { // the coded dance steps, carried over to the new bodies
  const d = DUMMY.p ||= plain({ turban: null, moustache: false, plain: true }); d.seed = p.seed; dance(d, kind, t, ph); d.updateMatrixWorld(true); const J = d.J, bo = dq(d.children[0]), up = dq(J.up), hd = dq(J.head), mix = k => bo.clone().slerp(up, k), R = p.rig;
  const S = { pelvis: bo, spine_01: mix(.4), spine_02: mix(.7), spine_03: up, neck_01: up.clone().slerp(hd, .5), Head: hd, clavicle_l: up, clavicle_r: up, upperarm_l: dq(J.sh1), lowerarm_l: dq(J.el1), hand_l: dq(J.el1), upperarm_r: dq(J['sh-1']), lowerarm_r: dq(J['el-1']), hand_r: dq(J['el-1']), thigh_l: dq(J.hip1), calf_l: dq(J.knee1), thigh_r: dq(J['hip-1']), calf_r: dq(J['knee-1']) }; S.foot_l = S.ball_l = bo.clone().slerp(S.calf_l, .3); S.foot_r = S.ball_r = bo.clone().slerp(S.calf_r, .3);
  B.forEach((k, i) => { const j = k.startsWith('hand') ? i - 1 : i; out.q[i].copy(S[k]).multiply(R.align.old[j]).multiply(R.rest[i]); }); out.h.set(d.children[0].position.x, R.hipY + d.children[0].position.y, 0); out.ground = kind !== 'ride' && kind !== 'sulk'; out.lift = Math.max(0, d.children[0].position.y); return out;
}
const buf = () => ({ q: B.map(() => Q()), h: V(), ground: false, lift: 0 }); let b1, b2, b3, b4;
// kind -> [clip, speed, starts fresh?]; face: brow, wide eyes, smile, sleepy lids
const KIND = {
  stand: ['idle', 1], look: ['idle-look-around', 1], talk: ['idle-talking', 1.1], phone: ['idle-talking-phone', 1], arms: ['idle-fold-arms', 1], no: ['idle-no', 1.1], tired: ['idle-tired', 1], yes: ['yes', 1.1], shock: ['surprise', 1.15, 1], cry: ['crying', 1], cheer: ['celebration', 1.1], angry: ['counter-angry', 1.1], give: ['counter-give', 1], show: ['counter-show', 1], eat: ['consume', .9], drink: ['drink', 1],
  drive: ['driving', 1], sit: ['sitting-idle02', 1], sitTalk: ['sitting-talking', 1.1], nod: ['sitting-nodding', 1], floor: ['ground-sit-idle', 1], walk: ['walk', 1.05], strut: ['walk-formal', 1], carry: ['walk-carry', 1], run: ['jog-fwd', 1.1], sprint: ['sprint', 1], push: ['push', 1], fall: ['death01', 1, 1], faint: ['death01', .9, 1], hit: ['hit-knockback', 1, 1], throw: ['overhand-throw', 1], pick: ['pick-up-kneeling', 1], work: ['fixing-kneeling', 1], water: ['farm-watering', 1], dig: ['mining', 1], chop: ['tree-chopping', 1], float: ['lift-air-idle', .8], swim: ['swim-fwd', 1], fly: ['swim-idle', .8], flip: ['back-flip', 1], zombie: ['zombie-walk-fwd', 1], crawl: ['crawl-fwd', 1], jumpUp: ['jump', 1], point: ['idle', 1], sulk: ['sitting-idle', .8], cycle: ['driving', 1], step: ['dance', 1]
};
export const STEP = { walk: 1.25, strut: 1.2, carry: 1.1, run: 3.1, sprint: 6 }; // metres a second at normal speed
// Clear glass: seen only at its edge and where the light shines on it, so the face behind stays bright. It writes depth, or the lens blur would smear it.
const glass = () => new T.ShaderMaterial({ transparent: true, depthWrite: true, toneMapped: false, vertexShader: 'varying vec3 n, v; void main() { vec4 p = modelViewMatrix * vec4(position, 1.); n = normalize(normalMatrix * normal); v = normalize(-p.xyz); gl_Position = projectionMatrix * p; }',
  fragmentShader: 'varying vec3 n, v; void main() { vec3 m = normalize(n); float e = pow(1. - abs(dot(m, normalize(v))), 3.2), g = smoothstep(.965, .985, dot(m, normalize(vec3(-.5, .62, .6)))) * .55 + smoothstep(.992, .996, dot(m, normalize(vec3(-.22, .72, .66)))) * .5; gl_FragColor = vec4(vec3(.74, .89, 1.), clamp(e * .75 + g, 0., .85)); }' });
const GEST = ['idle-talking', 'counter-give', 'idle-talking', 'counter-show']; // hands while speaking: another way for each sentence
const REST = { work: null, water: null, eat: 'idle', drink: 'idle' }; // what they do between two goes; null = straight on
const OLD = { bhangra: 1, clap: 1, nagin: 1, dhol: 1, lamp: 1, ride: 1, jump: 1 };
const MOOD = { shock: [1, .9, -.2, 0, .55], sulk: [-1, 0, -.9, .25], angry: [-1, .1, -.7, .1], arms: [-.7, 0, -.6, .2], cry: [.8, 0, -1, .5, .3], cheer: [.7, .3, 1, 0, .45], bhangra: [.6, .2, 1, 0, .35], clap: [.5, .1, 1, 0, .3], jump: [.8, .4, 1, 0, .55], dhol: [.5, 0, 1, 0, .3], nagin: [.4, 0, .8, .2], tired: [.3, 0, -.5, .5], sleep: [0, 0, .2, 1], point: [.4, .2, .3, 0], no: [-.3, 0, -.4, .1], run: [.7, .5, -.3, 0, .4], sprint: [.8, .7, -.4, 0, .5], fall: [1, 1, -.5, 0, .6], hit: [.8, .8, -.6, 0, .5], eat: [.3, 0, .6, .1], step: [.5, .1, 1, 0, .3], talk: [.25, 0, .3, 0] };
const DEF = [.1, 0, .25, 0, 0];
function sample(p, kind, t, ph, out) { if (OLD[kind]) return routine(p, kind, t, ph, out); if (kind === 'sleep') { clip(p, 'idle-to-lay', 9, out); return out; } const [c, sp, once] = KIND[kind] || KIND.stand, C = M.clips[c]; if (!C.loop && !once) { const L = C.n / 30 / sp, rest = REST[kind] ?? 'idle', wait = REST[kind] === null ? 0 : .9 + p.seed, D = L + wait - .45, x = ((t + ph * .7) % D + D) % D; clip(p, c, Math.min(x, L) * sp, out); const a = 1 - smooth(x / .45), b = smooth((x - L + .5) / .5), w = REST[kind] === null ? a : Math.max(t < .02 + D ? 0 : a, b); if (w > 0) { b4 ||= buf(); if (REST[kind] === null) clip(p, c, Math.min(L, x + D) * sp, b4); else clip(p, rest, t + p.seed * 3, b4); out.q.forEach((q, i) => q.slerp(b4.q[i], w)); out.h.lerp(b4.h, w); } return out; } return clip(p, c, t * sp * (STEP[kind] ? p.rate || 1 : 1) + (once ? 0 : ph * .7 + p.seed * 3), out); }
function reach(p, out, side, dir, dir2, w) { // point an arm along a direction (character space)
  const i = B.indexOf('upperarm_' + side), j = i + 1, R = p.rig, f = (n, d) => { const r = R.pos[n + 1].clone().sub(R.pos[n]).normalize(), q = Q().setFromUnitVectors(r, d.clone().normalize()).multiply(R.rest[n]); out.q[n].slerp(q, w); return q; }; f(i, dir); const q = f(j, dir2), h = q.multiply(R.rest[j].clone().invert()).multiply(R.rest[j + 1]); h.premultiply(Q().setFromAxisAngle(dir2.clone().cross(UP).normalize(), .5)); out.q[j + 1].slerp(h, w);
}
// Whoever holds something keeps that arm quiet while talking, showing or being surprised: only the free hand moves (30 December 2026: a cup stuck to a waving wrist).
const FREE = { eat: 1, drink: 1, phone: 1, walk: 1, strut: 1, run: 1, sprint: 1, carry: 1, work: 1, water: 1, throw: 1, give: 1, sleep: 1, faint: 1, fall: 1, hit: 1, drive: 1, cycle: 1, push: 1, pick: 1, dig: 1, chop: 1, float: 1, swim: 1, fly: 1, flip: 1, crawl: 1, jumpUp: 1 }; // these use the thing
const GRIP = { low: [[-.24, -1, .12], [-.2, -1, .42]], mid: [[-.3, -1, .16], [-.1, .1, 1]] };
function grip(p, out, w) { const [a, b] = GRIP[p.grip], m = p.o.left ? -1 : 1, d = x => V(x[0] * m, x[1], x[2]); if (w > 0) reach(p, out, p.o.left ? 'l' : 'r', d(a), d(b), w * .92); }
const BIG = { shock: 1, cheer: 1, point: 1, jump: 1, bhangra: 1, clap: 1, angry: 1, give: 1, no: 1, throw: 1 }; // movements that need a run-up
let LAGS; const lag = i => (LAGS ||= B.map(k => /pelvis|thigh|calf|foot|ball/.test(k) ? 0 : /spine/.test(k) ? .03 : /clav|upperarm/.test(k) ? .06 : /neck|Head/.test(k) ? .1 : /lowerarm/.test(k) ? .12 : .2))[i];
const wob = (t, s) => Math.sin(t * 2.1 + s) * .6 + Math.sin(t * 3.7 + s * 2.3) * .4;
export function act(p, kind, t, ph = 0, talk = { on: 0, open: 0 }) {
  b1 ||= buf(); b2 ||= buf(); const late = p.late || 0, go = BIG[kind], fresh = () => ({ k: kind, t0: go ? late : -9, prev: go ? 'stand' : null, pstart: 0, start: go ? late : 0, seen: t }); // stagger: `late` = when this one starts, so nobody moves at the same moment
  const H = p.hist ||= fresh(); if (t < H.seen - .001) Object.assign(H, fresh()); H.seen = t;
  if (H.k !== kind) { H.prev = H.k; H.pstart = H.start; H.k = kind; H.t0 = t; H.start = t; } const R = p.rig, once = k => KIND[k]?.[2] ? 1 : 0;
  const pose1 = (k, st, out) => { sample(p, k, once(k) ? t - st : t, ph, out); const TW = { stand: 1, look: 1, point: .5, arms: .75, no: .6, angry: .45, tired: .7, shock: .5 }[k]; if (TW && talk.on > 0) { b3 ||= buf(); { const f = talk.from ?? 0, g = GEST[Math.floor((f * 3.7 + p.seed * 11) % GEST.length)], C = M.clips[g], L = (C.n - 1) / 30, y = (t - f + .15) * 1.05; clip(p, g, C.loop ? t * 1.15 + p.seed * 3 : L - Math.abs(L - y % (2 * L)), b3); } out.q.forEach((q, i) => q.slerp(b3.q[i], talk.on * TW)); out.h.lerp(b3.h, talk.on * TW); }
    if (k === 'point') { const u = t - st, L = 2.6 + p.seed * .8, x = u % L, w = smooth(x / .4) * (1 - .82 * smooth((x - L + .95) / .5)), j = .16 * Math.exp(-((x - .62) ** 2) / .012) + .13 * Math.exp(-((x - 1.05) ** 2) / .012), s = wob(t * 1.6, p.seed) * .07 + j; // point, jab twice, let go, point again
      if (!(talk.on > .5)) { b3 ||= buf(); clip(p, 'idle-talking', t * 1.1 + p.seed * 3, b3); out.q.forEach((q, i) => q.slerp(b3.q[i], .55 * (1 - talk.on))); } { const L = !p.o.left === !!p.grip; reach(p, out, L ? 'l' : 'r', V(L ? .25 : -.25, .02 + s, 1), V(L ? .12 : -.12, .1 + s * 1.6, 1), w); } } return out; };
  const o = pose1(kind, H.start, b1); const w = H.prev ? smooth((t - H.t0) / .5) : 1; if (H.prev && t - H.t0 < .72) { pose1(H.prev, H.pstart, b2); o.q.forEach((q, i) => q.copy(qa.copy(b2.q[i]).slerp(q, smooth((t - H.t0 - lag(i)) / .5)))); // overlap: the hips go first, then chest, arms, head, and the hands come last
     o.h.lerpVectors(b2.h, o.h.clone(), w); o.ground = o.ground || b2.ground; }
  if (p.grip) { const on = k => FREE[k] ? 0 : 1; grip(p, o, H.prev ? lerp(on(H.prev), on(kind), smooth((t - H.t0) / .5)) : on(kind)); }
  // breathing, a living head, and nods while talking
  const lay = kind === 'sleep' || kind === 'faint' || kind === 'fall', e = new T.Euler(), hd = 5, s = p.seed * 9; if (!lay) { const n = talk.on; e.set((p.gazeUp || 0) + .035 * wob(t * .8, s) + n * (.07 * Math.sin(t * 7.3 + s) * .6 + talk.open * .09), (p.gaze || 0) + .07 * wob(t * .55, s + 2) + n * .09 * wob(t * 1.5, s), .03 * wob(t * .6, s + 4) + n * .06 * wob(t * 1.9, s + 1)); qa.setFromEuler(e); o.q[hd].premultiply(qa); qb.identity().slerp(qa, .5); o.q[4].premultiply(qb); }
  // anticipation: a short dip before a big movement or a first word, then a stretch, then it settles
  { const hop = (x, k) => x < 0 || x > .62 ? 0 : k * (x < .17 ? -Math.sin(x / .17 * Math.PI / 2) : -Math.cos((x - .17) / .45 * Math.PI * 1.5) * (1 - (x - .17) / .45)), y = 1 + (lay ? 0 : (go || H.prev ? hop(t - H.start, go ? .055 : .03) : 0) + (talk.on > 0 ? hop(t - (talk.from ?? 0) + .12, .02) : 0)); p.inner.scale.set(1 / Math.sqrt(y), y, 1 / Math.sqrt(y)); }
  // write to the bones, parents first
  const rq = R.rq; const world = {}; B.forEach((k, i) => { const par = R.par[i], pw = world[par.name] || (i ? null : rq); let P = pw; if (!P) { P = rq; } R.bones[i].quaternion.copy(P).invert().multiply(o.q[i]); world[R.bones[i].name] = o.q[i]; });
  const h = V(o.h.x + (R.pos[0].x), o.h.y, o.h.z + R.pos[0].z).applyMatrix4(R.rootInv); R.bones[0].position.copy(h);
  if (o.ground) { p.inner.position.y = 0; const y0 = low(p); p.inner.position.y = (R.ankle - y0) * (OLD[kind] ? 1 : w) + (o.lift || 0); } else p.inner.position.y = 0;
  mood(p, kind, H, t, w, talk);
}
function low(p) { let y = 9; const v = V(); for (const n of ['LeftFoot', 'RightFoot']) { let m = new T.Matrix4(), b = p.rig.b[n]; const chain = []; for (let x = b; x && x !== p.inner; x = x.parent) chain.push(x); for (const x of chain.reverse()) { x.updateMatrix(); m.multiply(x.matrix); } y = Math.min(y, v.setFromMatrixPosition(m).y); } return y; }
function mood(p, kind, H, t, w, talk) {
  const base = k => { const m = [...DEF]; (MOOD[k] || []).forEach((x, i) => m[i] = x); const E = moodAt(p, t); if (E) for (let i = 0; i < 5; i++) m[i] = lerp(m[i], E[0][i], E[1]); if (p.o.angry) { m[0] = Math.min(m[0], -.8); m[2] = -.6; } return m; }, a = base(kind), z = H.prev ? base(H.prev) : a, m = a.map((x, i) => lerp(z[i], x, w)), U = p.rig.U;
  const bt = (t * .31 + p.seed * 7) % 1, bl = bt < .045 ? Math.sin(bt / .045 * Math.PI) : 0, sq = talk.on * talk.open * .12;
  U.fS.value.set(clamp(Math.max(m[3], bl)), m[0] + talk.on * .35 * talk.open, m[1], m[2] * (1 - .5 * talk.on)); const idle = m[4] * (.75 + .25 * Math.sin(t * 5 + p.seed * 9)) * (1 - talk.on); U.fM.value.w = clamp(Math.max(idle, talk.open), 0, 1);
  const g = p.eye || [0, 0], n = Math.floor(t * .9 + p.seed * 17), r = k => ((Math.sin((n + k) * 78.23 + p.seed * 50) * 43758.5) % 1) * .3, f = ease(clamp((t * .9 + p.seed * 17 - n) * 9)); // small quick eye jumps, as real eyes make
  U.fV.value.set((talk.wide || 0) * talk.on, clamp(g[0] + lerp(r(0), r(1), f), -1, 1), clamp(g[1] + lerp(r(40), r(41), f) * .4, -1, 1));
}

// feelings a script can name for an actor: "mood": "scared", or [["happy"], ["scared", .6]] = from that part of the line on
const FEEL = { happy: [.4, .1, 1, .05, .2], laugh: [.6, 0, 1.2, .45, .5], scared: [1.1, 1, -.7, 0, .3], angry: [-1.2, .25, -.9, .08, 0], sad: [.9, 0, -1.1, .3, 0], shocked: [1.3, 1.2, -.3, 0, .7], smug: [-.35, -.2, .9, .32, 0], doubt: [-.8, -.2, -.5, .36, 0], tired: [.1, 0, -.6, .5, .1], calm: [.1, 0, .35, 0, 0] };
function moodAt(p, t) { const M = p.o.mood; if (!M) return null; if (typeof M === 'string') return [FEEL[M] || FEEL.calm, 1]; const u = t / (p.o.dur || 4); let i = 0; while (i < M.length - 1 && u >= (M[i + 1][1] || 0)) i++; const a = FEEL[M[i][0]] || FEEL.calm, z = i ? FEEL[M[i - 1][0]] || FEEL.calm : a, w = i ? smooth((u - M[i][1]) * (p.o.dur || 4) / .22) : 1; return [a.map((x, j) => lerp(z[j], x, w)), 1]; }

// ---------- who is who, and what they wear on their head ----------
export const WHO = {
  // nobody looks like anybody else: skin from fair to dark, height, width and colours (top and low: colour, brightness of the old cloth)
  uncle: ['teacher', { belly: .16, skin: 0xc98f66, tall: .95, wide: 1.08, bare: false }], aunty: ['woman-in-sweater', { skin: 0xc79a74, tall: .95, wide: 1.14, top: [0x9a2f78, .42] }], mummy: ['woman', { skin: 0xc08a62 }],
  boy: ['teen-character', { skin: 0xb47e55, tall: .97, wide: .95, top: [0x3a8a5c, .15] }], girl: ['woman', { bindi: false, hair: [0x3b1c0e, .05], shape: [.96, 1.03, 1], skin: 0xb57f58, wide: .9, tall: .93, top: [0x1f8790, .2], only: true }], kid: ['child', { skin: 0xc48d64 }],
  driver: ['mechanic', { skin: 0x8a5a3a, tall: .95, wide: 1.05, top: [0xb08a4a, .03], low: [0xa07c42, .03] }], dabbawala: ['man-in-t-shirt', { hair: [0xb9b6b0, .05], shape: [.95, 1.06, 1], skin: 0xb07a50, tall: .93, wide: .92, top: [0xe8e4d8, .11], low: [0xcfc8b4, .025] }],
  sabziwala: ['man', { shape: [.93, 1.05, 1], skin: 0x6f4429, tall: .91, wide: .92, top: [0x3f7d4e, .09], low: [0x6b6a62, .06] }], fufaji: ['businessman', { angry: true, belly: .14, skin: 0xb98660, wide: 1.06, tall: .98 }],
  dada: ['elderly-man', { skin: 0xb98560, bare: false }], dadi: ['elderly-woman', { skin: 0x99684a, tall: .94, top: [0x8a6bb0, .3], low: [0x6b4a8c, .09], bare: false }],
  chef: ['chef', { skin: 0xbf8c66 }], scientist: ['scientist'], cop: ['police-officer', { skin: 0x7d4e33, tall: 1.05, wide: 1.06, top: [0xa8884e, .04], low: [0x9a7a42, .04] }], batsman: ['man', { hair: [0x5a3216, .05], skin: 0x9a6846, tall: 1.05, top: [0x2a5da8, .11], low: [0x2a5da8, .08] }],
  sardar: ['businessman', { hair: [0xa9a6a2, .05], shape: [1.1, .97, 1.03], skin: 0xc4936c, tall: 1.08, wide: 1.1, top: [0x6a1f34, .03], low: [0x3a3f4a, .03] }], drummer: ['man-in-t-shirt', { shape: [1.12, .95, 1.04], dhol: true, skin: 0x7a4b30, wide: 1.1, top: [0xf0b429, .11], low: [0xe9e2d0, .025] }],
  kisaan: ['farmer-woman', { skin: 0x74482e }], bhai: ['man', { skin: 0xba845c, tall: 1.03 }]
};
export function named(as, a = {}) {
  const [n, o = {}] = WHO[as] || WHO.boy, p = body(n, { ...o, ...(a.angry ? { angry: true } : {}), seed: a.seed ?? ((as.length * 37 + as.charCodeAt(0) * 13) % 97) / 97, left: a.left, mood: a.mood }); return finish(p, { ...o, helmet: a.space });
}
function finish(p, o) {
  if (o.helmet) { const h = new T.Mesh(new T.SphereGeometry(.62, 48, 32), glass()), r = new T.Mesh(new T.TorusGeometry(.37, .05, 12, 40), mat(0xe6ebf2, { roughness: .35 })); h.position.y = .06; h.renderOrder = 5; h.userData.live = true; r.rotation.x = Math.PI / 2; r.position.set(0, -.44, -.03); p.J.head.add(h, r); }
  return p;
}
const MEN = ['man', 'businessman', 'man-in-t-shirt', 'teacher', 'teen-character', 'mechanic'], WOMEN = ['woman', 'woman-in-sweater', 'teen-girl'];
function dressed(o) { // for scenes that describe a person by clothes
  const k = (o.kurta || 7) % 89, n = o.woman ? WOMEN[k % 3] : o.beard ? 'elderly-man' : o.glasses ? 'teacher' : MEN[k % 6]; return finish(body(n, { angry: o.angry, belly: o.belly, seed: k / 89 + (o.skin || 0) * .17 }), { helmet: o.helmet });
}
