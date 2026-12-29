// The hand-drawn look: flat comic shading, painted leaves and grass, violet shadows and ink lines around everything.
import { T } from 'kit';
const steps = (() => { const d = new Uint8Array([96, 96, 176, 255, 255, 255]), t = new T.DataTexture(d, 6, 1, T.RedFormat); t.minFilter = t.magFilter = T.NearestFilter; t.needsUpdate = true; return t; })();
const NOISE = `
float gh(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float gn(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(gh(i), gh(i + vec3(1, 0, 0)), f.x), mix(gh(i + vec3(0, 1, 0)), gh(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(gh(i + vec3(0, 0, 1)), gh(i + vec3(1, 0, 1)), f.x), mix(gh(i + vec3(0, 1, 1)), gh(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
vec2 leaf(vec3 p) { vec3 i = floor(p), f = fract(p); float a = 9., id = 0.; for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) for (int z = -1; z < 2; z++) { vec3 g = vec3(x, y, z), o = vec3(gh(i + g), gh(i + g + 7.1), gh(i + g + 13.7)); vec3 d = g + o - f; float t = o.x * 6.28; d.xy = mat2(cos(t), -sin(t), sin(t), cos(t)) * d.xy; float r = length(d * vec3(1.7, .75, 1.2)); if (r < a) { a = r; id = o.y; } } return vec2(a, id); }`;
function paint(m, o, indoors) { // brush marks in the colour itself: leaves on everything green, soft strokes on the rest
  const old = o.onBeforeCompile, key = Object.hasOwn(o, 'customProgramCacheKey') ? o.customProgramCacheKey() : 'x', big = !m.isSkinnedMesh, leafy = big && !indoors;
  return { key: 'ink-' + key + (big ? 'b' : '') + (leafy ? 'l' : ''), f: (s, r) => { old?.call(o, s, r); if (!big) return;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 gW;').replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 w = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nw = instanceMatrix * w;\n#endif\ngW = (modelMatrix * w).xyz; }');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 gW;' + NOISE).replace('#include <alphamap_fragment>', `#include <alphamap_fragment>
    { vec3 c = diffuseColor.rgb; float far = length(gW - cameraPosition), green = smoothstep(1.04, 1.3, c.g / max(c.r, .001)) * smoothstep(1.15, 1.6, c.g / max(c.b, .001)) * step(.02, c.g) * ${leafy ? '1.' : '0.'};
      if (green > .01) { float k = far < 14. ? 3.4 : far < 34. ? 1.7 : .45; vec2 l = leaf(gW * k); float dab = smoothstep(.62, .56, l.x); vec3 lite = c * mix(1.12, 1.5, l.y) + vec3(.03, .03, 0.), dark = c * vec3(.62, .76, .82); vec3 q = mix(mix(dark, c, .35), l.y > .55 ? lite : l.y > .25 ? c : dark, dab); q *= .9 + .2 * gn(gW * .35); diffuseColor.rgb = mix(c, q, green * (gW.y < .06 && far > 9. ? .55 : .85)); }
      else { float n = gn(gW * vec3(1.6, 3.4, 1.6)) * .6 + gn(gW * 7.) * .4; diffuseColor.rgb = c * (.93 + .14 * smoothstep(.42, .58, n)); } }`); } };
}
export const toon = (s, indoors) => s.traverse(x => { if (!x.isMesh) return; const one = a => {
  if (!(a.isMeshStandardMaterial || a.isMeshLambertMaterial) || (a.transparent && a.opacity < 1)) return a; if (a.userData.ink) return a.userData.ink;
  const m = new T.MeshToonMaterial({ map: a.map, color: a.color, emissive: a.emissive, emissiveMap: a.emissiveMap, emissiveIntensity: a.emissiveIntensity, side: a.side, vertexColors: a.vertexColors, transparent: a.transparent, alphaTest: a.alphaTest, fog: a.fog, gradientMap: steps }); m.name = a.name;
  const p = paint(x, a, indoors); m.onBeforeCompile = p.f; m.customProgramCacheKey = () => p.key; return a.userData.ink = m; }; x.material = Array.isArray(x.material) ? x.material.map(one) : one(x.material); });
// ---------- the last step of every picture: colours, ink lines, paper ----------
export function inker(R, w, h) {
  const rt = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, depthTexture: new T.DepthTexture(w, h, T.UnsignedIntType) }), cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), U = { tC: { value: rt.texture }, tD: { value: rt.depthTexture }, px: { value: new T.Vector2(1 / w, 1 / h) }, k: { value: w / 1080 }, nf: { value: new T.Vector2() } };
  const m = new T.ShaderMaterial({ uniforms: U, depthTest: false, depthWrite: false, toneMapped: false, vertexShader: 'varying vec2 v; void main() { v = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: `varying vec2 v; uniform sampler2D tC, tD; uniform vec2 px, nf; uniform float k;
    float h2(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); } float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + 1.), f.x), f.y); }
    float iz(vec2 p) { float d = texture2D(tD, p).r; return (nf.y - d * (nf.y - nf.x)) / (nf.x * nf.y); } // 1 / distance: straight on every flat surface, so only real edges show
    float edge(vec2 u, float r, float c) { vec2 a = vec2(r * px.x, 0.), b = vec2(0., r * px.y); return max(max(abs(iz(u + a) + iz(u - a) - 2. * c), abs(iz(u + b) + iz(u - b) - 2. * c)), max(abs(iz(u + a + b) + iz(u - a - b) - 2. * c), abs(iz(u + a - b) + iz(u - a + b) - 2. * c)) * .8); }
    void main() { vec2 s = v / px / k, wob = (vec2(n2(s * .045), n2(s * .045 + 40.)) - .5) * 2.2 * k * px, u = v + wob; float c0 = iz(u), z = 1. / c0, r = mix(2.1, 1.1, smoothstep(6., 45., z)) * k * (.75 + .5 * n2(s * .02 + 9.));
      u = (floor(u / px) + .5) * px; c0 = iz(u); float r0 = max(1., floor(r)), e = mix(edge(u, r0, c0), edge(u, r0 + 1., c0), clamp(r - r0, 0., 1.)) / max(c0, 1e-5);
      float ink = smoothstep(.0035, .009, e) * mix(.95, .35, smoothstep(14., 90., z)); if (z > 400.) ink = 0.;
      vec3 c = texture2D(tC, v).rgb * .95; c = c / (1. + max(vec3(0.), c - .82) * .55); c = clamp(c, 0., 1.); c = mix(c * 12.92, 1.055 * pow(max(c, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, c));
      float L = dot(c, vec3(.3, .59, .11)); c = mix(vec3(L), c, 1.1); c = mix(c * vec3(.86, .8, 1.06) + vec3(.02, .0, .035), c, smoothstep(.08, .5, L)); c = mix(c, c * vec3(1.03, 1.01, .95), smoothstep(.55, .95, L));
      c = mix(c, c * .2 + vec3(.035, .012, .055), ink); c *= .975 + .05 * n2(s * .9) * n2(s * .21 + 3.); gl_FragColor = vec4(c, 1.); }` });
  const q = new T.Scene(); const f = new T.Mesh(new T.PlaneGeometry(2, 2), m); f.frustumCulled = false; q.add(f);
  return (scene, c) => { U.nf.value.set(c.near, c.far); R.setRenderTarget(rt); R.render(scene, c); R.setRenderTarget(null); const u = R.shadowMap.needsUpdate; R.render(q, cam); R.shadowMap.needsUpdate = u; };
}
