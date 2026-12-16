// Renders out/*.json with lottie-web (headless Chromium) into preview GIFs + a contact sheet.
// usage: node tools/preview.js [name ...]   (needs: npm i lottie-web in tools/)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const OUT = path.join(__dirname, '..', 'out');
const PREV = process.env.PREV_DIR || path.join(__dirname, '..', 'preview');
const LOTTIE = require.resolve('lottie-web/build/player/lottie.min.js', { paths: [__dirname] });
const BGS = { dark: '#0E1621', light: '#DCE3EA' };   // Telegram dark / light chat backgrounds
(async () => {
  fs.mkdirSync(PREV, { recursive: true });
  const MP4 = process.argv.includes('--mp4');
  const args = process.argv.slice(2).filter(a => a !== '--mp4');
  const names = args.length ? args
    : fs.readdirSync(OUT).filter(f => f.endsWith('.json')).map(f => f.slice(0, -5));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 512, height: 512 } });
  await page.setContent('<html><body style="margin:0"><div id="c" style="width:512px;height:512px"></div></body></html>');
  await page.addScriptTag({ path: LOTTIE });
  for (const name of names) {
    const data = JSON.parse(fs.readFileSync(path.join(OUT, name + '.json'), 'utf8'));
    for (const [bgName, bg] of Object.entries(BGS)) {
      const dir = fs.mkdtempSync(path.join(require('os').tmpdir(), 'frames-'));
      const frames = await page.evaluate(async ({ data, bg, step }) => {
        const host = document.getElementById('c'); host.innerHTML = '';
        const anim = lottie.loadAnimation({ container: host, renderer: 'svg', loop: false, autoplay: false,
          animationData: data });
        await new Promise(r => anim.addEventListener('DOMLoaded', r));
        const svg = host.querySelector('svg');
        svg.setAttribute('width', 512); svg.setAttribute('height', 512);
        const out = document.createElement('canvas'); out.width = 512; out.height = 512;
        const ctx = out.getContext('2d'); const res = [];
        for (let f = 0; f < data.op; f += step) {
          anim.goToAndStop(f, true);
          const xml = new XMLSerializer().serializeToString(svg);
          const img = new Image();
          await new Promise(r => { img.onload = r; img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(xml); });
          ctx.fillStyle = bg; ctx.fillRect(0, 0, 512, 512); ctx.drawImage(img, 0, 0, 512, 512);
          res.push(out.toDataURL('image/png').split(',')[1]);
        }
        anim.destroy(); return res;
      }, { data, bg, step: MP4 ? 1 : 2 });
      frames.forEach((b, i) => fs.writeFileSync(path.join(dir, `f${String(i).padStart(4, '0')}.png`), Buffer.from(b, 'base64')));
      if (MP4) {
        const mp4 = path.join(PREV, `${path.basename(name)}-${bgName}.mp4`);
        execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-stream_loop', '3', '-framerate', '60', '-i', path.join(dir, 'f%04d.png'),
          '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', mp4]);
        fs.rmSync(dir, { recursive: true }); console.log('wrote', mp4); continue;
      }
      const gif = path.join(PREV, `${path.basename(name)}-${bgName}.gif`);
      execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '30', '-i', path.join(dir, 'f%04d.png'),
        '-vf', 'scale=256:256:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse', gif]);
      if (bgName === 'dark') fs.copyFileSync(path.join(dir, 'f0030.png'), path.join(PREV, `${path.basename(name)}-still.png`));
      fs.rmSync(dir, { recursive: true });
      console.log('wrote', gif);
    }
  }
  await browser.close();
})();
