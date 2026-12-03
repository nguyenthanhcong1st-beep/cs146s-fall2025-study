const form = document.getElementById('task-form');
const titleInput = document.getElementById('title');
const detailsInput = document.getElementById('details');
const formError = document.getElementById('form-error');
const submitBtn = document.getElementById('submit-btn');
const cancelBtn = document.getElementById('cancel-btn');
const editorHeading = document.getElementById('editor-title-heading');

const listEl = document.getElementById('task-list');
const listError = document.getElementById('list-error');
const progressEl = document.getElementById('progress-count');

const confirmDialog = document.getElementById('confirm-dialog');
const confirmTitle = document.getElementById('confirm-title');

const toast = document.getElementById('toast');

const API = '/api/tasks';
let tasks = [];
let filter = 'all';
let editingId = null;
let toastTimer = null;

function showMessage(el, text) {
  el.textContent = text;
  el.hidden = false;
}

function hideMessage(el) {
  el.hidden = true;
}

function showToast(text) {
  toast.textContent = text;
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 2800);
}

async function api(path, options = {}) {
  const res = await fetch(`${API}${path || ''}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    throw new Error((data && data.error) || `Yêu cầu thất bại (${res.status}).`);
  }
  return data;
}

async function loadTasks() {
  try {
    tasks = await api();
    hideMessage(listError);
  } catch (err) {
    tasks = [];
    showMessage(listError, err.message);
  }
  render();
}

async function createTask() {
  const created = await api('', {
    method: 'POST',
    body: JSON.stringify({ title: titleInput.value, details: detailsInput.value }),
  });
  tasks.unshift(created);
  showToast('Đã thêm công việc.');
}

async function updateTask() {
  const updated = await api(`/${editingId}`, {
    method: 'PUT',
    body: JSON.stringify({ title: titleInput.value, details: detailsInput.value }),
  });
  tasks = tasks.map((t) => (t.id === updated.id ? updated : t));
  showToast('Đã cập nhật công việc.');
}

function toggleTask(task) {
  return api(`/${task.id}`, {
    method: 'PUT',
    body: JSON.stringify({ done: !task.done }),
  });
}

async function handleToggle(task) {
  try {
    const updated = await toggleTask(task);
    tasks = tasks.map((t) => (t.id === updated.id ? updated : t));
    hideMessage(listError);
    render();
  } catch (err) {
    showMessage(listError, err.message);
  }
}

function handleDelete(task) {
  confirmTitle.textContent = task.title;
  confirmDialog.returnValue = '';
  confirmDialog.showModal();

  confirmDialog.addEventListener('close', async () => {
    if (confirmDialog.returnValue !== 'confirm') return;
    try {
      await api(`/${task.id}`, { method: 'DELETE' });
      tasks = tasks.filter((t) => t.id !== task.id);
      if (editingId === task.id) resetForm();
      hideMessage(listError);
      render();
      showToast('Đã xóa công việc.');
    } catch (err) {
      showMessage(listError, err.message);
    }
  }, { once: true });
}

function render() {
  const visible = tasks.filter((t) =>
    filter === 'active' ? !t.done : filter === 'done' ? t.done : true
  );

  const doneCount = tasks.filter((t) => t.done).length;
  progressEl.textContent = `${doneCount}/${tasks.length} đã xong`;

  listEl.replaceChildren();

  if (visible.length === 0) {
    const li = document.createElement('li');
    li.className = 'empty';
    li.textContent = tasks.length ? 'Không có công việc trong bộ lọc này.' : 'Chưa có công việc nào.';
    listEl.appendChild(li);
    return;
  }

  for (const task of visible) {
    listEl.appendChild(buildTaskItem(task));
  }
}

class PlannerTask extends HTMLElement {
  set task(task) {
    renderTask(this, task);
  }
}

customElements.define('planner-task', PlannerTask);

function buildTaskItem(task) {
  const li = document.createElement('li');
  li.className = task.done ? 'task-item is-done' : 'task-item';
  const card = document.createElement('planner-task');
  card.task = task;
  li.append(card);
  return li;
}

function renderTask(card, task) {

  const top = document.createElement('div');
  top.className = 'task-top';

  const title = document.createElement('h3');
  title.className = 'task-title';
  title.textContent = task.title;

  const badge = document.createElement('span');
  badge.className = `badge ${task.done ? 'badge-done' : 'badge-active'}`;
  badge.textContent = task.done ? 'Đã xong' : 'Đang làm';

  top.append(title, badge);

  const actions = document.createElement('div');
  actions.className = 'task-actions';

  const editBtn = document.createElement('button');
  editBtn.type = 'button';
  editBtn.className = 'btn btn-ghost btn-small';
  editBtn.textContent = 'Sửa';
  editBtn.addEventListener('click', () => startEdit(task));

  const toggleBtn = document.createElement('button');
  toggleBtn.type = 'button';
  toggleBtn.className = 'btn btn-ghost btn-small';
  toggleBtn.textContent = task.done ? 'Mở lại' : 'Hoàn thành';
  toggleBtn.addEventListener('click', () => handleToggle(task));

  const deleteBtn = document.createElement('button');
  deleteBtn.type = 'button';
  deleteBtn.className = 'btn btn-danger-ghost btn-small';
  deleteBtn.textContent = 'Xóa';
  deleteBtn.addEventListener('click', () => handleDelete(task));

  actions.append(editBtn, toggleBtn, deleteBtn);
  card.append(top, actions);

  if (task.details) {
    const details = document.createElement('p');
    details.className = 'task-details';
    details.textContent = task.details;
    card.append(details);
  }
}

function startEdit(task) {
  editingId = task.id;
  titleInput.value = task.title;
  detailsInput.value = task.details || '';
  editorHeading.textContent = 'Chỉnh sửa công việc';
  submitBtn.textContent = 'Lưu thay đổi';
  cancelBtn.hidden = false;
  hideMessage(formError);
  titleInput.focus();
}

function resetForm() {
  editingId = null;
  form.reset();
  editorHeading.textContent = 'Công việc mới';
  submitBtn.textContent = 'Thêm công việc';
  cancelBtn.hidden = true;
  hideMessage(formError);
}

cancelBtn.addEventListener('click', resetForm);

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  hideMessage(formError);

  try {
    if (editingId) {
      await updateTask();
    } else {
      await createTask();
    }
    resetForm();
    render();
  } catch (err) {
    showMessage(formError, err.message);
  }
});

for (const btn of document.querySelectorAll('.filter')) {
  btn.addEventListener('click', () => {
    filter = btn.dataset.filter;
    for (const b of document.querySelectorAll('.filter')) {
      b.classList.toggle('is-active', b === btn);
    }
    render();
  });
}

loadTasks();
