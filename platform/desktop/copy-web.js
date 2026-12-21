// Copies the page built by `make wasm-web` (build/web, at the repository root) into ./web, which electron-builder packs.
// Plain Node, so it works the same on Windows, macOS and Linux (the Makefile needs a Unix shell).
const fs = require('fs');
const path = require('path');
const from = path.join(__dirname, '..', '..', 'build', 'web');
const to = path.join(__dirname, 'web');
const files = ['index.html', 'prepare.js', 'ui'];
if (!fs.existsSync(path.join(from, 'index.html'))) {
  console.error('build/web is missing. Build the page first (in the Docker container: python3 tools/wasm_link.py && make wasm-web).');
  process.exit(1);
}
fs.rmSync(to, { recursive: true, force: true });
fs.mkdirSync(to, { recursive: true });
for (const f of files) fs.cpSync(path.join(from, f), path.join(to, f), { recursive: true });
for (const f of fs.readdirSync(from)) if (f.startsWith('tagforce.')) fs.cpSync(path.join(from, f), path.join(to, f));
console.log('web/ ready:', fs.readdirSync(to).join(', '));
