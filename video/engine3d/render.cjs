// Draws the frames in headless Chromium and pipes them to ffmpeg.
// usage: node render.cjs VIDEO_DIR bounds.json TOTAL NODE_MODULES FONTS out.mp4 F0 F1      -> one part of the video
//        node render.cjs VIDEO_DIR bounds.json TOTAL NODE_MODULES FONTS out_dir at 1.2,3.4  -> still pictures (seconds)
const http = require('http'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const [V, B, TOTAL, NM, FONTS, OUT, A, Z] = process.argv.slice(2);
let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require(path.join(NM, 'playwright'))); }
const roots = { '/npm/': NM, '/fonts/': FONTS, '/video/': V, '/engine/': __dirname }, types = { '.js': 'text/javascript', '.json': 'application/json', '.html': 'text/html' };
const data = { fps: +(process.env.FPS || 30), script: JSON.parse(fs.readFileSync(path.join(V, 'script.json'))), bounds: JSON.parse(fs.readFileSync(B)), said: fs.existsSync(B.replace('.bounds.', '.said.')) ? JSON.parse(fs.readFileSync(B.replace('.bounds.', '.said.'))) : [], total: +TOTAL, custom: fs.existsSync(path.join(V, 'scene.js')), q: +(process.env.Q || 1.4), sub: +(process.env.SUB || 1) };
const page0 = `<!doctype html><canvas id=c></canvas><script>window.DATA=${JSON.stringify(data)}</script><script type="importmap">{"imports":{"three":"/npm/three/build/three.module.js","three/addons/":"/npm/three/examples/jsm/","kit":"/engine/kit.js"}}</script><script type="module" src="/engine/player.js"></script>`;
const srv = http.createServer((q, s) => {
  if (q.url === '/') { s.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); return s.end(page0); }
  for (const r in roots) if (q.url.startsWith(r)) { const f = path.join(roots[r], path.normalize('/' + q.url.slice(r.length))); if (fs.existsSync(f)) { s.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); return s.end(fs.readFileSync(f)); } }
  s.writeHead(404); s.end();
});
srv.listen(0, '127.0.0.1', async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); let code = 0;
  try {
    const p = await b.newPage(); p.on('console', m => { if (!/GPU stall/.test(m.text())) console.log('page:', m.text().slice(0, 400)); }); p.on('pageerror', e => console.log('page error:', String(e).slice(0, 400)));
    p.setDefaultTimeout(120000); await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.READY||window.FAILED'); const f = await p.evaluate('window.FAILED'); if (f) throw Error(f);
    const shot = async (fn, x) => Buffer.from((await p.evaluate(([fn, x]) => window[fn](x), [fn, x])).split(',')[1], 'base64');
    if (A === 'at') for (const t of Z.split(',')) fs.writeFileSync(path.join(OUT, `t${(+t).toFixed(2).padStart(6, '0')}.jpg`), await shot('renderAt', +t));
    else {
      const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', process.env.FPS || '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });
      const done = new Promise(r => ff.on('close', r)); for (let i = +A; i < +Z; i++) { if (!ff.stdin.write(await shot('renderFrame', i))) await new Promise(r => ff.stdin.once('drain', r)); if (i % 60 === 0) console.log('frame', i, 'of', Z); } ff.stdin.end(); code = await done;
    }
  } catch (e) { console.log('STOP:', String(e.stack || e).slice(0, 900)); code = 1; }
  await b.close(); process.exit(code);
});
