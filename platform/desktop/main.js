// Desktop shell: the browser build (build/web) in an Electron window. A tiny HTTP server on 127.0.0.1 serves it with
// the COOP/COEP headers the game's threads need (SharedArrayBuffer), exactly as `make wasm-serve` does. The game files
// are not part of the package: the page asks for the user's own disc image.
const { app, BrowserWindow, Menu, shell } = require('electron');
const http = require('http');
const fs = require('fs');
const path = require('path');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json',
  '.data': 'application/octet-stream', '.css': 'text/css', '.png': 'image/png', '.ttf': 'font/ttf' };

// the page lives next to this file once packaged (extraResources), or in ../../build/web when run from the repository
function webRoot() {
  for (const d of [path.join(process.resourcesPath || '', 'web'), path.join(__dirname, 'web'), path.join(__dirname, '../../build/web')])
    if (fs.existsSync(path.join(d, 'index.html'))) return d;
  throw new Error('web build not found: run `make wasm-web` (or `make desktop`) first');
}

function serve(root) {
  return new Promise((resolve) => {
    const srv = http.createServer((req, res) => {
      let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
      if (p === '/') p = '/index.html';
      const f = path.join(root, path.normalize(p));
      if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end(); return; }
      res.writeHead(200, {
        'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream',
        'Content-Length': fs.statSync(f).size,
        'Cross-Origin-Opener-Policy': 'same-origin',
        'Cross-Origin-Embedder-Policy': 'require-corp',
        'Cross-Origin-Resource-Policy': 'same-origin',
      });
      fs.createReadStream(f).pipe(res);
    });
    srv.listen(0, '127.0.0.1', () => resolve(srv.address().port));
  });
}

// fixed port-independent origin is not needed: the page keeps its saves through the game's own download/upload buttons,
// and localStorage (speed) follows the origin, so reuse the same port when it is free
async function start() {
  const port = await serve(webRoot());
  Menu.setApplicationMenu(null);
  const win = new BrowserWindow({ width: 1100, height: 760, title: 'Tag Force', autoHideMenuBar: true,
    webPreferences: { backgroundThrottling: false, contextIsolation: true } });
  win.webContents.setWindowOpenHandler(({ url }) => { shell.openExternal(url); return { action: 'deny' }; });
  win.loadURL(`http://127.0.0.1:${port}/index.html`);
}

// WebGL2 on the GPU even when Chromium's blocklist would refuse it; the audio context may start without a click
app.commandLine.appendSwitch('ignore-gpu-blocklist');
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
app.whenReady().then(start);
app.on('window-all-closed', () => app.quit());
