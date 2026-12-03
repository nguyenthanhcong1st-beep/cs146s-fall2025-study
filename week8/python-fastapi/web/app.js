const byId = (id) => document.getElementById(id);
const editor = byId('editor');
const title = byId('title');
const details = byId('details');
const filter = byId('filter');
const list = byId('tasks');
const empty = byId('empty');
const message = byId('message');
let tasks = [];
let editing = null;
let busy = false;

function resetEditor() {
  editing = null;
  editor.reset();
  byId('editor-title').textContent = 'Thêm công việc';
  byId('save').textContent = 'Thêm công việc';
  byId('cancel').hidden = true;
}

function startEdit(task) {
  editing = task.id;
  title.value = task.title;
  details.value = task.details;
  byId('editor-title').textContent = 'Sửa công việc';
  byId('save').textContent = 'Lưu thay đổi';
  byId('cancel').hidden = false;
  message.textContent = '';
  title.focus();
}

function button(text, handler, className = '') {
  const element = document.createElement('button');
  element.textContent = text;
  element.className = className;
  element.disabled = busy;
  element.addEventListener('click', handler);
  return element;
}

function render() {
  list.replaceChildren();
  const completed = tasks.filter((task) => task.done).length;
  byId('count').textContent = completed + '/' + tasks.length + ' đã xong';
  const visible = tasks.filter((task) =>
    filter.value === 'all' || task.done === (filter.value === 'done')
  );
  empty.hidden = visible.length !== 0;
  empty.textContent = tasks.length ? 'Không có công việc trong bộ lọc này.' : 'Chưa có công việc. Thêm việc đầu tiên ở bên cạnh.';

  for (const task of visible) {
    const item = document.createElement('li');
    const heading = document.createElement('h3');
    heading.textContent = task.title;
    const state = document.createElement('span');
    state.className = task.done ? 'tag done' : 'tag';
    state.textContent = task.done ? 'Đã xong' : 'Đang làm';
    const row = document.createElement('div');
    row.className = 'task-head';
    row.append(heading, state);
    item.append(row);
    if (task.details) {
      const notes = document.createElement('p');
      notes.className = 'notes';
      notes.textContent = task.details;
      item.append(notes);
    }
    const actions = document.createElement('div');
    actions.className = 'controls';
    actions.append(
      button(task.done ? 'Mở lại' : 'Hoàn thành', () => saveTask({...task, done: !task.done}, task.id)),
      button('Sửa', () => startEdit(task)),
      button('Xóa', () => removeTask(task), 'danger'),
    );
    item.append(actions);
    list.append(item);
  }
  for (const field of editor.elements) field.disabled = busy;
}

async function api(path, method = 'GET', data) {
  const options = data ? {
    method, headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data),
  } : {method};
  const response = await fetch(path, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(typeof error.detail === 'string' ? error.detail : 'Không thể lưu. Hãy kiểm tra tiêu đề và ghi chú.');
  }
  return response.status === 204 ? null : response.json();
}

async function run(action, notice = '') {
  if (busy) return;
  busy = true;
  message.textContent = '';
  render();
  try {
    await action();
    message.textContent = notice;
  } catch (failure) {
    message.textContent = failure.message;
  } finally {
    busy = false;
    render();
  }
}

async function saveTask(task, id = null, closeEditor = false) {
  const payload = {title: task.title, details: task.details, done: task.done};
  await run(async () => {
    const saved = id === null
      ? await api('/api/tasks', 'POST', payload)
      : await api('/api/tasks/' + id, 'PUT', payload);
    tasks = id === null ? [saved, ...tasks] : tasks.map((current) => current.id === id ? saved : current);
    if (closeEditor) resetEditor();
  }, 'Đã lưu công việc.');
}

function removeTask(task) {
  if (!window.confirm('Xóa công việc này?')) return;
  return run(async () => {
    await api('/api/tasks/' + task.id, 'DELETE');
    tasks = tasks.filter((current) => current.id !== task.id);
    if (task.id === editing) resetEditor();
  }, 'Đã xóa công việc.');
}

editor.addEventListener('submit', (event) => {
  event.preventDefault();
  if (!title.value.trim()) {
    message.textContent = 'Hãy nhập tiêu đề.';
    return;
  }
  const current = tasks.find((task) => task.id === editing);
  saveTask({title: title.value, details: details.value, done: current?.done ?? false}, editing, true);
});

byId('cancel').addEventListener('click', () => { resetEditor(); title.focus(); });
filter.addEventListener('change', render);
run(async () => { tasks = await api('/api/tasks'); });
