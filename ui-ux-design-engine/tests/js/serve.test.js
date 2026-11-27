// The static server must never hand Chromium a port it refuses to navigate to (ERR_UNSAFE_PORT).
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const B = require(path.join(__dirname, '..', '..', 'scripts', 'lib', 'browser.js'));

test('serveStatic never returns a Chromium-unsafe port', async () => {
  const seen = new Set();
  for (let i = 0; i < 150; i++) {
    const s = await B.serveStatic(path.join(__dirname, '..', 'fixtures', 'marketing-site'));
    const port = Number(new URL(s.origin).port);
    seen.add(port);
    await s.close();
    assert.ok(!B.UNSAFE_PORTS.has(port), `unsafe port ${port}`);
  }
  assert.ok(seen.size > 1, 'ports should vary');
});
