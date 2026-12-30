// The finished 3D look: soft shade where things touch (from the depth picture), a blurred background like a real lens,
// a gentle glow, warm film colours, living ground (grass, flowers, grain) and a sky that fades towards the horizon.
import { T, mat, rng } from 'kit';
const NOISE = `
float gh(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float gn(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(gh(i), gh(i + vec3(1, 0, 0)), f.x), mix(gh(i + vec3(0, 1, 0)), gh(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(gh(i + vec3(0, 0, 1)), gh(i + vec3(1, 0, 1)), f.x), mix(gh(i + vec3(0, 1, 1)), gh(i + vec3(1, 1, 1)), f.x), f.y), f.z); }`;
function grain(a) { // plain colours get the small unevenness of real paint, cloth and earth
  if (!a.isMeshStandardMaterial || a.map || a.transparent || a.userData.live || a.emissiveIntensity > .5 && a.emissive.getHex()) return a; if (a.userData.grain) return a.userData.grain;
  const m = a.clone(); m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 gW;').replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 w = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nw = instanceMatrix * w;\n#endif\ngW = (modelMatrix * w).xyz; }');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 gW;' + NOISE).replace('#include <alphamap_fragment>', '#include <alphamap_fragment>\n{ float far = length(gW - cameraPosition), n = gn(gW * .55) * .5 + gn(gW * 2.3) * .3 + gn(gW * 11.) * .2 * smoothstep(26., 8., far); diffuseColor.rgb *= .84 + .32 * n; }'); };
  m.customProgramCacheKey = () => 'gg-grain'; return a.userData.grain = m;
}
export const finish = s => s.traverse(x => { if (!x.isMesh || x.isSkinnedMesh || x.userData.live || x.userData.grass) return; x.material = Array.isArray(x.material) ? x.material.map(grain) : grain(x.material); });
// Grass and small flowers around the actors, moving in the wind. free(x, z) says where grass may grow.
export function meadow(s, free, o = {}) {
  const q = rng(77), n = o.n || 26000, g = new T.BufferGeometry(), P = [], N = [], I = []; for (let b = 0; b < 3; b++) { const a = b * 2.1, dx = Math.cos(a), dz = Math.sin(a), k = P.length / 3; for (const [w, h, l] of [[-.013, 0, 0], [.013, 0, 0], [-.01, .5, .03], [.01, .5, .03], [0, 1, .1]]) { P.push(dx * w - dz * (l + .03), h, dz * w + dx * (l + .03)); N.push(0, 1, 0); } I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2, k + 2, k + 3, k + 4); }
  g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setIndex(I); const T0 = { value: 0 }, m = mat(0xffffff, { side: 2, roughness: .9 });
  m.onBeforeCompile = r => { r.uniforms.tw = T0; r.vertexShader = r.vertexShader.replace('#include <common>', '#include <common>\nuniform float tw; varying float gy;').replace('#include <begin_vertex>', '#include <begin_vertex>\ngy = position.y; { vec3 o = instanceMatrix[3].xyz; float w = sin(tw * 1.7 + o.x * .8 + o.z * .5) * .10 + sin(tw * 4.1 + o.x * 2.3) * .035; transformed.x += w * position.y * position.y; }'); r.fragmentShader = r.fragmentShader.replace('#include <common>', '#include <common>\nvarying float gy;').replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= mix(.78, 1.16, gy);').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize((viewMatrix * vec4(0., 1., .25, 0.)).xyz);'); };
  const G = new T.InstancedMesh(g, m, n), d = new T.Object3D(), c = new T.Color(), base = new T.Color(o.color || 0x79b84e); let i = 0, tries = 0;
  while (i < n && tries++ < n * 5) { const r = q(), x = (q() - .5) * (10 + 26 * r), z = 6.5 - r * 34 * (.4 + .6 * q()); if (!free(x, z)) continue; const h = (.06 + q() * .09) * (1 + r * .8); d.position.set(x, o.y || 0, z); d.rotation.y = q() * 6.28; d.scale.set(1 + r * 1.8, h, 1 + r * 1.8); d.updateMatrix(); G.setMatrixAt(i, d.matrix); c.copy(base).offsetHSL((q() - .5) * .025, (q() - .5) * .08, (q() - .5) * .05); G.setColorAt(i, c); i++; }
  G.count = i; G.castShadow = false; G.receiveShadow = true; G.frustumCulled = false; G.userData.grass = true; s.add(G);
  if (o.flowers !== false) { const f = new T.InstancedMesh(new T.SphereGeometry(.045, 8, 6), mat(0xffffff, { roughness: .6 }), 170); let j = 0; tries = 0; while (j < 170 && tries++ < 900) { const x = (q() - .5) * 22, z = 4 - q() * 17; if (!free(x, z)) continue; d.position.set(x, .1 + q() * .06, z); d.scale.set(1, .6, 1); d.updateMatrix(); f.setMatrixAt(j, d.matrix); f.setColorAt(j++, c.setHex([0xffffff, 0xffd84a, 0xff8ab0, 0xb79bff][Math.floor(q() * 4)])); } f.count = j; f.castShadow = false; f.frustumCulled = false; s.add(f); }
  return t => { T0.value = t; };
}
export function skyDome(s, top, low) { // colours of the sky from the horizon up
  const g = new T.SphereGeometry(900, 24, 16), m = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, fog: false, uniforms: { a: { value: new T.Color(top) }, b: { value: new T.Color(low) } }, vertexShader: 'varying vec3 v; void main() { v = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'uniform vec3 a, b; varying vec3 v; void main() { float k = pow(clamp(v.y * 1.7 + .02, 0., 1.), .6); gl_FragColor = vec4(mix(b, a, k), 1.); }' });
  const d = new T.Mesh(g, m); d.frustumCulled = false; d.renderOrder = -9; s.add(d); return d;
}
const VS = 'varying vec2 v; void main() { v = uv; gl_Position = vec4(position.xy, 0., 1.); }', DEPTH = 'uniform sampler2D tD; uniform vec2 nf; float dz(vec2 p) { float d = texture2D(tD, p).r; return nf.x * nf.y / (nf.y - d * (nf.y - nf.x)); }';
export function studio(R, w, h) {
  const rt = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, depthTexture: new T.DepthTexture(w, h, T.UnsignedIntType) }), hw = w >> 1, hh = h >> 1, ao = new T.WebGLRenderTarget(hw, hh), shade = new T.WebGLRenderTarget(hw, hh), blur = new T.WebGLRenderTarget(hw, hh, { type: T.HalfFloatType }), soft = new T.WebGLRenderTarget(hw, hh, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }), flat = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const nf = { value: new T.Vector2() }, fo = { value: new T.Vector2() }, foc = { value: new T.Vector2(6, 1) }, tD = { value: rt.depthTexture }, S = (u, f) => new T.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, toneMapped: false, vertexShader: VS, fragmentShader: 'varying vec2 v;' + DEPTH + f });
  // shade: how much of the small space around a point is filled by other things
  const A = S({ tD, nf, fo }, `uniform vec2 fo; vec3 at(vec2 p) { float z = dz(p); return vec3((p * 2. - 1.) * fo * z, -z); }
    void main() { vec3 p = at(v); if (-p.z > 90.) { gl_FragColor = vec4(1.); return; } vec2 e = vec2(1.) / vec2(${hw}., ${hh}.); vec3 r = at(v + vec2(e.x, 0.)) - p, l = p - at(v - vec2(e.x, 0.)), u = at(v + vec2(0., e.y)) - p, d = p - at(v - vec2(0., e.y)); vec3 n = normalize(cross(abs(r.z) < abs(l.z) ? r : l, abs(u.z) < abs(d.z) ? u : d));
      float a = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.283, s = 0.; float R1 = .55, sc = R1 / (-p.z);
      for (int i = 0; i < 12; i++) { float k = (float(i) + .5) / 12., g = a + float(i) * 2.39996; vec3 q = at(v + vec2(cos(g), sin(g)) * k * sc / fo * .5) - p; float dd = dot(q, q); s += max(0., dot(q, n) - .012 * -p.z * .25) / (dd + .02) * smoothstep(R1 * R1 * 1.6, 0., dd); }
      gl_FragColor = vec4(vec3(clamp(1. - s * .115, 0., 1.)), 1.); }`);
  const C = S({ tC: { value: rt.texture }, tD, nf }, 'uniform sampler2D tC; void main() { gl_FragColor = vec4(min(texture2D(tC, v).rgb, vec3(6.)), 1.); }');
  // the soft shade smoothed and the background blur, both at half size: they are soft anyway, and this halves the time for a picture
  const G = S({ tA: { value: ao.texture }, tD, nf }, `uniform sampler2D tA; vec2 px = vec2(${(1 / hw).toFixed(8)}, ${(1 / hh).toFixed(8)});
    void main() { float z = dz(v), oa = 0., ow = 0.; for (int x = -2; x < 3; x++) for (int y = -2; y < 3; y++) { vec2 q = v + vec2(x, y) * px; float k = exp(-abs(dz(q) - z) / (.03 * z) - float(x * x + y * y) * .12); oa += texture2D(tA, q).r * k; ow += k; } gl_FragColor = vec4(vec3(oa / ow), 1.); }`);
  const B = S({ tS: { value: soft.texture }, tD, nf, foc }, `uniform sampler2D tS; uniform vec2 foc; vec2 px = vec2(${(1 / hw).toFixed(8)}, ${(1 / hh).toFixed(8)});
    float far(vec2 p) { float z = dz(p); return z > 400. ? .6 : clamp((z - foc.x - foc.y) / (foc.x * 3.2), 0., 1.); }
    vec3 lens(float r) { vec3 s = vec3(0.); float w = 0., l = max(0., log2(r * .55)); for (int i = 0; i < 14; i++) { float k = sqrt((float(i) + .5) / 14.), g = float(i) * 2.39996; vec2 o = vec2(cos(g), sin(g)) * k * r * px; float z = dz(v + o), m = smoothstep(foc.x + foc.y * .35, foc.x + foc.y, z) + .02; vec3 c = textureLod(tS, v + o, l).rgb; m *= 1. + dot(c, vec3(.33)); s += c * m; w += m; } return s / w; }
    void main() { float b = far(v); for (int i = 0; i < 4; i++) b = max(b, far(v + vec2(i < 2 ? -1. : 1., i % 2 == 0 ? -1. : 1.) * px)); gl_FragColor = vec4(b > .02 && foc.y <= 50. ? lens(1.5 + b * 8.5 * float(${hw}) / 756.) : vec3(0.), 1.); }`);
  const F = S({ tC: { value: rt.texture }, tA: { value: shade.texture }, tB: { value: blur.texture }, tS: { value: soft.texture }, tD, nf, foc }, `uniform sampler2D tC, tA, tB, tS; uniform vec2 foc; vec2 px = vec2(${(1 / hw).toFixed(8)}, ${(1 / hh).toFixed(8)});
    vec3 film(vec3 x) { x *= .62; return clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.); }
    void main() { float z = dz(v), oa = 0., ow = 0.; vec2 g0 = v / px - .5, g1 = fract(g0); for (int x = 0; x < 2; x++) for (int y = 0; y < 2; y++) { vec2 e = vec2(x, y), q = (floor(g0) + e + .5) * px, w = mix(1. - g1, g1, e); float k = exp(-abs(dz(q) - z) / (.03 * z)) * w.x * w.y + 1e-5; oa += texture2D(tA, q).r * k; ow += k; } float a = oa / ow;
      vec3 c = texture2D(tC, v).rgb; float b = clamp((z - foc.x - foc.y) / (foc.x * 3.2), 0., 1.); if (z > 400.) b = .6; b *= foc.y > 50. ? 0. : 1.;
      if (b > .02) c = mix(c, texture2D(tB, v).rgb, smoothstep(.02, .16, b));
      c *= mix(vec3(.36, .29, .42), vec3(1.), mix(a, 1., smoothstep(30., 80., z)));
      vec3 g = textureLod(tS, v, 4.).rgb * .5 + textureLod(tS, v, 5.5).rgb * .5; c += max(vec3(0.), g - .8) * .22;
      c = film(c); c = mix(c * 12.92, 1.055 * pow(max(c, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, c));
      float L = dot(c, vec3(.3, .59, .11)); c = mix(vec3(L), c, 1.16); c = mix(c * vec3(.93, .94, 1.07) + vec3(.008, .004, .018), c, smoothstep(0., .45, L)); c = mix(c, c * vec3(1.02, 1.005, .965), smoothstep(.5, .95, L));
      gl_FragColor = vec4(c + (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) / 255., 1.); }`);
  const q = new T.Scene(), f = new T.Mesh(new T.PlaneGeometry(2, 2)); f.frustumCulled = false; q.add(f); const go = (m, to) => { f.material = m; R.setRenderTarget(to); R.render(q, flat); };
  return (scene, c, focus = 6, deep = 3) => { nf.value.set(c.near, c.far); const k = Math.tan(c.fov * Math.PI / 360); fo.value.set(k * c.aspect, k); foc.value.set(focus, deep); R.setRenderTarget(rt); R.render(scene, c); const u = R.shadowMap.needsUpdate; R.shadowMap.needsUpdate = false; go(A, ao); go(G, shade); go(C, soft); go(B, blur); go(F, null); R.shadowMap.needsUpdate = u; };
}
