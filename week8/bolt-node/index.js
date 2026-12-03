'use strict';

const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');

const {
  TASK_FILE,
  readTasks,
  writeTasks,
  validateTaskInput,
} = require('./store');

const PORT = Number(process.env.PORT || 4173);
const HOST = process.env.HOST || '127.0.0.1';

const PUBLIC_DIR = path.join(__dirname, 'public');
const STATIC_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
  '.json': 'application/json; charset=utf-8',
};

function sendJson(res, statusCode, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(statusCode, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
  });
  res.end(body);
}

function readBody(req) {
  const type = (req.headers['content-type'] || '').split(';')[0].trim().toLowerCase();
  if (type !== 'application/json') {
    req.resume();
    return Promise.reject(Object.assign(new Error('Cần gửi dữ liệu JSON.'), { statusCode: 415 }));
  }
  return new Promise((resolve, reject) => {
    const chunks = [];
    let size = 0;
    req.on('data', (chunk) => {
      size += chunk.length;
      if (size <= 64 * 1024) chunks.push(chunk);
    });
    req.on('end', () => {
      if (size > 64 * 1024) {
        reject(Object.assign(new Error('Nội dung yêu cầu quá lớn.'), { statusCode: 413 }));
        return;
      }
      try {
        resolve(JSON.parse(Buffer.concat(chunks).toString('utf8')));
      } catch {
        reject(Object.assign(new Error('Dữ liệu JSON không hợp lệ.'), { statusCode: 400 }));
      }
    });
    req.on('error', reject);
  });
}

async function handleApi(req, res, url) {
  const parts = url.pathname.split('/').filter(Boolean); // ['api', 'tasks', ':id'?]

  if (parts[0] !== 'api' || parts[1] !== 'tasks' || parts.length > 3) {
    sendJson(res, 404, { error: 'Không tìm thấy tài nguyên.' });
    return;
  }

  const taskId = parts[2] || null;

  if (taskId) {
    // Finish reading the request before entering the synchronous file mutation.
    const updating = req.method === 'PUT' || req.method === 'PATCH';
    const input = updating ? validateTaskInput(await readBody(req), { requireTitle: false }) : null;
    const tasks = readTasks();
    const index = tasks.findIndex((t) => t.id === taskId);
    if (index === -1) {
      sendJson(res, 404, { error: 'Không tìm thấy công việc này.' });
      return;
    }
    if (req.method === 'GET') {
      sendJson(res, 200, tasks[index]);
      return;
    }
    if (updating) {
      const current = tasks[index];
      tasks[index] = {
        ...current,
        title: input.titleProvided ? input.title : current.title,
        details: input.detailsProvided ? input.details : current.details,
        done: input.done !== undefined ? input.done : current.done,
      };
      writeTasks(tasks);
      sendJson(res, 200, tasks[index]);
      return;
    }
    if (req.method === 'DELETE') {
      tasks.splice(index, 1);
      writeTasks(tasks);
      sendJson(res, 200, { ok: true });
      return;
    }
  } else {
    if (req.method === 'GET') {
      sendJson(res, 200, readTasks().reverse());
      return;
    }
    if (req.method === 'POST') {
      const input = validateTaskInput(await readBody(req));
      const tasks = readTasks();
      const task = {
        id: crypto.randomUUID(),
        title: input.title,
        details: input.details,
        done: input.done !== undefined ? input.done : false,
        createdAt: new Date().toISOString(),
      };
      tasks.push(task);
      writeTasks(tasks);
      sendJson(res, 201, task);
      return;
    }
  }

  res.setHeader('Allow', 'GET, POST, PUT, PATCH, DELETE');
  sendJson(res, 405, { error: 'Phương thức không được hỗ trợ.' });
}

function serveStatic(res, url) {
  const names = { '/': 'index.html', '/styles.css': 'styles.css', '/app.js': 'app.js' };
  const name = Object.hasOwn(names, url.pathname) && names[url.pathname];
  if (!name) {
    sendJson(res, 404, { error: 'Không tìm thấy trang.' });
    return;
  }
  const filePath = path.join(PUBLIC_DIR, name);

  fs.readFile(filePath, (err, content) => {
    if (err) {
      sendJson(res, 404, { error: 'Không tìm thấy trang.' });
      return;
    }
    const type = STATIC_TYPES[path.extname(filePath)] || 'application/octet-stream';
    res.writeHead(200, { 'Content-Type': type, 'Cache-Control': 'no-cache' });
    res.end(content);
  });
}

const server = http.createServer(async (req, res) => {
  try {
    const { host, origin } = req.headers;
    if ((HOST === '127.0.0.1' && host !== `127.0.0.1:${PORT}` && host !== `localhost:${PORT}`)
      || (origin && origin !== `http://${host}`)) {
      sendJson(res, 403, { error: 'Địa chỉ truy cập không hợp lệ.' });
      return;
    }
    const url = new URL(req.url, 'http://localhost');
    if (url.pathname.startsWith('/api/')) {
      await handleApi(req, res, url);
    } else {
      serveStatic(res, url);
    }
  } catch (err) {
    const statusCode = err.statusCode || 500;
    const message = statusCode === 500 ? 'Đã xảy ra lỗi máy chủ. Vui lòng thử lại.' : err.message;
    if (statusCode === 500) console.error(err);
    sendJson(res, statusCode, { error: message });
  }
});

server.listen(PORT, HOST, () => {
  console.log(`Pocket Planner đang chạy tại http://${HOST}:${PORT}`);
  console.log(`Lưu trữ công việc tại: ${TASK_FILE}`);
});
