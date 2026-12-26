// Pixel Boxe Arena - servidor local/online (HTTP estático + WebSocket relay)
// Modos:
//   LOCAL:  node server.js  -> abra http://localhost:8080
//   ONLINE: hospede este server em um serviço Node (Render/Railway/Fly/VPS) com WSS/HTTPS
//           e aponte o jogo para wss://SEU-DOMINIO
//
// O front (este HTML) pode ser hospedado no GitHub Pages. O WebSocket precisa de um host Node.

const http = require('http');
const fs = require('fs');
const path = require('path');
const WebSocket = require('ws');

const PORT = process.env.PORT || 8080;
const ROOT = __dirname;

function contentType(file) {
  const ext = path.extname(file).toLowerCase();
  return ({
    '.html': 'text/html; charset=utf-8',
    '.js': 'application/javascript; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.json': 'application/json; charset=utf-8',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.gif': 'image/gif',
    '.svg': 'image/svg+xml',
    '.ico': 'image/x-icon',
    '.wav': 'audio/wav',
    '.mp3': 'audio/mpeg',
  })[ext] || 'application/octet-stream';
}

function serveFile(res, filePath) {
  fs.readFile(filePath, (err, data) => {
    if (err) {
      res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8', 'Access-Control-Allow-Origin': '*' });
      res.end('Not found');
      return;
    }
    res.writeHead(200, {
      'Content-Type': contentType(filePath),
      'Access-Control-Allow-Origin': '*',
      'Cache-Control': 'no-cache',
    });
    res.end(data);
  });
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url || '/', `http://${req.headers.host || 'localhost'}`);
  const pathname = decodeURIComponent(url.pathname || '/');

  if (pathname === '/health' || pathname === '/status') {
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Access-Control-Allow-Origin': '*' });
    res.end(JSON.stringify({ ok: true, service: 'pixel-boxe-arena', rooms: rooms.size, uptime: process.uptime() }));
    return;
  }

  if (pathname === '/' || pathname === '/index.html') {
    const candidates = ['index.html', 'jogoboxluta ver1.html', 'jogoboxluta ver1.htm'];
    for (const name of candidates) {
      const p = path.join(ROOT, name);
      if (fs.existsSync(p)) return serveFile(res, p);
    }
    res.writeHead(200, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Pixel Boxe Arena server OK (coloque index.html na pasta).');
    return;
  }

  // arquivos estáticos locais (somente dentro da pasta)
  const safe = path.normalize(pathname).replace(/^(\.\.\/)+/, '');
  const filePath = path.join(ROOT, safe);
  if (!filePath.startsWith(ROOT)) {
    res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Forbidden');
    return;
  }

  if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) return serveFile(res, filePath);

  res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8', 'Access-Control-Allow-Origin': '*' });
  res.end('Not found');
});

const wss = new WebSocket.Server({ server });
const rooms = new Map(); // roomCode -> { host, guest, roomName, createdAt }

function send(ws, obj) {
  if (ws && ws.readyState === WebSocket.OPEN) {
    try { ws.send(JSON.stringify(obj)); } catch (_) {}
  }
}

function roomInfo(room) {
  return { host: !!room.host, guest: !!room.guest, roomName: room.roomName };
}

function cleanupRoom(code) {
  const room = rooms.get(code);
  if (!room) return;
  if (!room.host && !room.guest) rooms.delete(code);
}

wss.on('connection', (ws, req) => {
  ws._room = null;
  ws._role = null;
  ws.isAlive = true;
  ws.on('pong', () => { ws.isAlive = true; });

  ws.on('message', (raw) => {
    let msg;
    try { msg = JSON.parse(raw.toString()); } catch { return; }
    if (!msg || typeof msg !== 'object') return;

    // compat: responde ping do app (também pode ser relay por peer)
    if (msg.type === 'ping' && !msg.room && !ws._room) {
      // ping de keepalive simples (sem sala) - ignora
      return;
    }

    if (msg.type === 'create') {
      let roomName = (msg.roomName || 'Sala Pixel Boxe').trim() || 'Sala Pixel Boxe';
      const code = String(msg.room || '').trim().toUpperCase().slice(0, 6);
      if (!/^[0-9]{6}$/.test(code)) {
        return send(ws, { type: 'error', message: 'Código inválido. Use 6 dígitos numéricos.' });
      }
      let room = rooms.get(code);
      if (!room) { room = { host: null, guest: null, roomName: roomName, createdAt: Date.now() }; rooms.set(code, room); }
      if (room.host && room.host.readyState === WebSocket.OPEN) {
        return send(ws, { type: 'error', message: 'Sala já tem host. Use outro código ou entre como convidado.' });
      }
      room.host = ws; ws._room = code; ws._role = 'host';
      room.roomName = roomName;
      send(ws, { type: 'created', room: code, role: 'host', roomName: roomName, serverTime: Date.now() });
      if (room.guest && room.guest.readyState === WebSocket.OPEN) send(room.guest, { type: 'peer_joined' });
      return;
    }

    if (msg.type === 'join') {
      const code = String(msg.room || '').trim().toUpperCase().slice(0, 6);
      const room = rooms.get(code);
      if (!room || !room.host || room.host.readyState !== WebSocket.OPEN) {
        return send(ws, { type: 'error', message: 'Sala não encontrada. Peça o código do host.' });
      }
      if (room.guest && room.guest.readyState === WebSocket.OPEN) {
        return send(ws, { type: 'error', message: 'Sala cheia.' });
      }
      room.guest = ws; ws._room = code; ws._role = 'guest';
      send(ws, { type: 'joined', room: code, role: 'guest', serverTime: Date.now() });
      send(room.host, { type: 'peer_joined', room: code });
      // start
      send(room.host, { type: 'start', room: code, serverTime: Date.now() });
      send(room.guest, { type: 'start', room: code, serverTime: Date.now() });
      return;
    }

    // relay (inclui ping/pong/input/state do jogo)
    const code = ws._room;
    if (!code) return;
    const room = rooms.get(code);
    if (!room) return;
    const peer = ws._role === 'host' ? room.guest : room.host;
    if (peer && peer.readyState === WebSocket.OPEN) {
      // repassa mensagem original (sem quebrar campos como seq/t)
      const out = { ...msg, from: ws._role };
      send(peer, out);
    }
  });

  ws.on('close', () => {
    const code = ws._room;
    if (!code) return;
    const room = rooms.get(code);
    if (!room) return;
    if (room.host === ws) room.host = null;
    if (room.guest === ws) room.guest = null;
    const peer = room.host || room.guest;
    if (peer) send(peer, { type: 'peer_left' });
    cleanupRoom(code);
  });

  ws.on('error', () => {});
});

// keepalive
const ka = setInterval(() => {
  wss.clients.forEach((ws) => {
    if (!ws.isAlive) { try { ws.terminate(); } catch(_){} return; }
    ws.isAlive = false;
    try { ws.ping(); } catch(_){}
  });
}, 30000);
wss.on('close', () => clearInterval(ka));

server.listen(PORT, () => {
  console.log('Pixel Boxe Arena server listening on port ' + PORT);
  console.log('Local:  http://localhost:' + PORT);
  console.log('WS:     ws://localhost:' + PORT);
});
