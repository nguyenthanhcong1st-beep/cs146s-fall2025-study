'use strict';

const fs = require('node:fs');
const path = require('node:path');

const TASK_FILE = process.env.TASK_FILE || path.join('data', 'tasks.json');

const TITLE_MAX = 120;
const NOTES_MAX = 4000;

function ensureDir() {
  fs.mkdirSync(path.dirname(TASK_FILE), { recursive: true });
}

function readTasks() {
  try {
    const raw = fs.readFileSync(TASK_FILE, 'utf8');
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) throw new Error('Task file must hold an array.');
    return parsed;
  } catch (err) {
    if (err.code === 'ENOENT') return [];
    throw err;
  }
}

function writeTasks(tasks) {
  ensureDir();
  const tmp = `${TASK_FILE}.${process.pid}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(tasks, null, 2), 'utf8');
  fs.renameSync(tmp, TASK_FILE);
}

class ValidationError extends Error {
  constructor(message, statusCode = 422) {
    super(message);
    this.statusCode = statusCode;
  }
}

function normalizeText(value) {
  return typeof value === 'string' ? value.trim() : '';
}

function validateTaskInput(body, { requireTitle = true } = {}) {
  if (body === null || typeof body !== 'object' || Array.isArray(body)) {
    throw new ValidationError('Dữ liệu gửi lên không hợp lệ.', 400);
  }

  const titleProvided = body.title !== undefined;
  const title = normalizeText(body.title);
  const detailsProvided = body.details !== undefined;
  const details = normalizeText(body.details);
  const done = body.done;

  if (titleProvided || requireTitle) {
    if (title.length < 1 || title.length > TITLE_MAX) {
      throw new ValidationError(`Tiêu đề phải từ 1 đến ${TITLE_MAX} ký tự.`);
    }
  }
  if (detailsProvided && (typeof body.details !== 'string' || details.length > NOTES_MAX)) {
    throw new ValidationError(`Ghi chú tối đa ${NOTES_MAX} ký tự.`);
  }
  if (done !== undefined && typeof done !== 'boolean') {
    throw new ValidationError('Trạng thái "done" phải là true hoặc false.');
  }

  return { title, details, done, titleProvided, detailsProvided };
}

module.exports = { TASK_FILE, readTasks, writeTasks, validateTaskInput, ValidationError, TITLE_MAX, NOTES_MAX };
