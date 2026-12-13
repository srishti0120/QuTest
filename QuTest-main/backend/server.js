/**
 * server.js
 * Instant zero-dependency local web server for Q-EXAM using built-in Node.js.
 * 
 * Usage in VS Code terminal:
 *   node server.js
 * 
 * Opens at: http://localhost:8000/
 */

const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = 8000;

const MIME_TYPES = {
  '.html': 'text/html; charset=UTF-8',
  '.css': 'text/css; charset=UTF-8',
  '.js': 'application/javascript; charset=UTF-8',
  '.json': 'application/json',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon'
};

const server = http.createServer((req, res) => {
  let urlPath = req.url.split('?')[0];

  // SPA fallback routing
  if (
    urlPath === '/' ||
    urlPath === '/dashboard' ||
    urlPath === '/exam' ||
    urlPath === '/results' ||
    urlPath === '/bb84-lab' ||
    urlPath === '/inspector'
  ) {
    urlPath = '/index.html';
  }

  const filePath = path.join(__dirname, urlPath);

  fs.readFile(filePath, (err, content) => {
    if (err) {
      if (err.code === 'ENOENT') {
        res.writeHead(404, { 'Content-Type': 'text/html' });
        res.end('<h1>404 Not Found</h1><p>The requested file does not exist.</p>');
      } else {
        res.writeHead(500, { 'Content-Type': 'text/plain' });
        res.end(`Server Error: ${err.code}`);
      }
      return;
    }

    const ext = path.extname(filePath).toLowerCase();
    const contentType = MIME_TYPES[ext] || 'application/octet-stream';

    res.writeHead(200, {
      'Content-Type': contentType,
      'Access-Control-Allow-Origin': '*'
    });
    res.end(content);
  });
});

server.listen(PORT, () => {
  console.log('\n======================================================');
  console.log('🌸 Q-EXAM Quantum Portal is running!');
  console.log(`✨ Open in your browser: http://localhost:${PORT}/`);
  console.log('======================================================\n');
});
