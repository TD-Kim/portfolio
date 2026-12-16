// build.py 가 만든 out/*.html 을 A4 PDF 로 만든다 (나눔명조·나눔고딕 내장)
//   python3 tools/freelance/build.py && node tools/freelance/render.js
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const dir = path.join(__dirname, 'out');
  const b = await chromium.launch(); const p = await b.newPage();
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('.html'))) {
    await p.goto('file://' + path.join(dir, f), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    const out = path.join(dir, f.replace(/\.html$/, '.pdf'));
    await p.pdf({ path: out, printBackground: true, preferCSSPageSize: true });
    console.log('saved', out);
  }
  await b.close();
})();
