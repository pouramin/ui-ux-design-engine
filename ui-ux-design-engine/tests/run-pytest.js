#!/usr/bin/env node
// Portable pytest launcher: tries python3, python, then `py -3` (Windows), and picks the
// first interpreter that actually has pytest installed. Exit 3 if none does.
const { spawnSync } = require('node:child_process');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const candidates = [['python3'], ['python'], ['py', '-3']];
for (const [cmd, ...pre] of candidates) {
  const probe = spawnSync(cmd, [...pre, '-c', 'import pytest'], { stdio: 'ignore' });
  if (probe.status === 0) {
    const r = spawnSync(cmd, [...pre, '-m', 'pytest', 'tests/python', '-q', ...process.argv.slice(2)], { cwd: root, stdio: 'inherit' });
    process.exit(r.status === null ? 3 : r.status);
  }
}
console.error('No Python interpreter with pytest found (tried python3, python, py -3). Run: pip install pytest');
process.exit(3);
