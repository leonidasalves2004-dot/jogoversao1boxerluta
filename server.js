// Pixel Boxe Arena - servidor simples de multiplayer online (relay WebSocket)
// Uso:
//   npm install ws
//   node server.js
// Depois abra o jogo no navegador, escolha ONLINE (SALA), informe ws://localhost:8080 e o código da sala.

const http = require('http');
const WebSocket = require('ws');

const PORT = process.env.PORT || 8080;
const server = http.createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'text/plain; charset=utf-8' });
  res.end('Pixel Boxe Arena WS server OK\n');
});

const wss = new WebSocket.Server({ server });
const rooms = new Map(); // roomCode -> { host, guest }

function send(ws, obj) {
  if (ws && ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify(obj));
}

function roomInfo(room) {
  return { host: !!room.host, guest: !!room.guest };
}

function cleanupRoom(code) {
  const room = rooms.get(code);
  if (!room) return;
  if (!room.host && !room.guest) rooms.delete(code);
}

wss.on('connection', (ws) => {
  ws._room = null;
  ws._role = null;

  ws.on('message', (raw) => {
    let msg;
    try { msg = JSON.parse(raw.toString()); } catch { return; }

    if (msg.type === 'create') {
      const code = String(msg.room || '').trim().toUpperCase().slice(0, 12);
      if (!code) return send(ws, { type: 'error', message: 'Código de sala inválido.' });
      let room = rooms.get(code);
      if (!room) { room = { host: null, guest: null }; rooms.set(code, room); }
      if (room.host && room.host.readyState === WebSocket.OPEN) {
        return send(ws, { type: 'error', message: 'Sala já tem host. Use outro código ou entre como convidado.' });
      }
      room.host = ws; ws._room = code; ws._role = 'host';
      send(ws, { type: 'created', room: code, role: 'host' });
      if (room.guest) send(room.guest, { type: 'peer_joined' });
      return;
    }

    if (msg.type === 'join') {
      const code = String(msg.room || '').trim().toUpperCase().slice(0, 12);
      const room = rooms.get(code);
      if (!room || !room.host || room.host.readyState !== WebSocket.OPEN) {
        return send(ws, { type: 'error', message: 'Sala não encontrada. Peça o código do host.' });
      }
      if (room.guest && room.guest.readyState === WebSocket.OPEN) {
        return send(ws, { type: 'error', message: 'Sala cheia.' });
      }
      room.guest = ws; ws._room = code; ws._role = 'guest';
      send(ws, { type: 'joined', room: code, role: 'guest' });
      send(room.host, { type: 'peer_joined', room: code });
      // tell host to start
      send(room.host, { type: 'start', room: code });
      send(room.guest, { type: 'start', room: code });
      return;
    }

    // relay
    const code = ws._room;
    if (!code) return;
    const room = rooms.get(code);
    if (!room) return;
    const peer = ws._role === 'host' ? room.guest : room.host;
    if (peer && peer.readyState === WebSocket.OPEN) {
      send(peer, { ...msg, from: ws._role });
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
});

server.listen(PORT, () => {
  console.log('Pixel Boxe Arena server listening on port ' + PORT);
});
