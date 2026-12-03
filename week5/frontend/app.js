async function fetchJSON(url, options) {
  const response = await fetch(url, options);
  if (response.status === 204) return;
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const detail = Array.isArray(body.detail)
      ? body.detail.map(({ loc, msg }) => [loc?.at(-1), msg].filter(Boolean).join(': ')).join('. ')
      : body.detail;
    throw new Error(typeof detail === 'string' ? detail : `Request failed (${response.status}).`);
  }
  return response.json();
}

function sendJSON(url, method, payload) {
  return fetchJSON(url, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
}

function createButton(label, handler) {
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = label;
  button.addEventListener('click', handler);
  return button;
}

function setupNotes() {
  const form = document.getElementById('note-form');
  const title = document.getElementById('note-title');
  const content = document.getElementById('note-content');
  const submit = document.getElementById('note-submit');
  const cancel = document.getElementById('note-cancel');
  const list = document.getElementById('notes');
  const status = document.getElementById('note-status');

  let notes = [];
  let editingId = null;
  let busy = false;

  function render() {
    list.replaceChildren();
    for (const note of notes) {
      const row = document.createElement('li');
      const label = document.createElement('span');
      label.textContent = `${note.title}: ${note.content}`;
      const edit = createButton('Edit', () => {
        editingId = note.id;
        title.value = note.title;
        content.value = note.content;
        status.textContent = '';
        render();
        title.focus();
      });
      const remove = createButton('Delete', () => deleteNote(note));
      edit.disabled = busy;
      remove.disabled = busy;
      row.append(label, edit, remove);
      list.appendChild(row);
    }

    title.disabled = content.disabled = submit.disabled = cancel.disabled = busy;
    submit.textContent = editingId === null ? 'Add note' : 'Save note';
    cancel.hidden = editingId === null;
  }

  // Serialize Notes requests so a previous optimistic snapshot cannot overwrite a later edit.
  async function runRequest(request, failureMessage) {
    if (busy) return false;
    const previous = notes;
    busy = true;
    status.textContent = '';
    render();
    try {
      await request();
      return true;
    } catch (error) {
      notes = previous;
      status.textContent = `${failureMessage} ${error.message}`;
      return false;
    } finally {
      busy = false;
      render();
    }
  }

  function resetEditor() {
    editingId = null;
    form.reset();
  }

  cancel.addEventListener('click', () => {
    resetEditor();
    status.textContent = '';
    render();
    title.focus();
  });

  async function deleteNote(note) {
    if (busy || !window.confirm(`Delete “${note.title}”?`)) return;
    const deleted = await runRequest(async () => {
      notes = notes.filter(({ id }) => id !== note.id);
      render();
      await fetchJSON(`/notes/${note.id}`, { method: 'DELETE' });
      if (editingId === note.id) resetEditor();
    }, 'Could not delete the note.');
    if (deleted) status.textContent = 'Note deleted.';
  }

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const payload = { title: title.value.trim(), content: content.value.trim() };
    if (!payload.title || !payload.content) {
      status.textContent = 'Enter a title and content.';
      return;
    }

    const id = editingId;
    const saved = await runRequest(async () => {
      if (id === null) {
        const note = await sendJSON('/notes/', 'POST', payload);
        notes = [...notes, note];
      } else {
        notes = notes.map((note) => note.id === id ? { ...note, ...payload } : note);
        render();
        const updated = await sendJSON(`/notes/${id}`, 'PUT', payload);
        notes = notes.map((note) => note.id === id ? updated : note);
      }
      resetEditor();
    }, 'Could not save the note.');
    if (saved) status.textContent = id === null ? 'Note added.' : 'Note saved.';
  });

  runRequest(async () => {
    notes = await fetchJSON('/notes/');
  }, 'Could not load notes.');
}

function setupActionItems() {
  const form = document.getElementById('action-form');
  const description = document.getElementById('action-desc');
  const add = document.getElementById('action-add');
  const filter = document.getElementById('action-filter');
  const bulk = document.getElementById('action-bulk');
  const list = document.getElementById('actions');
  const status = document.getElementById('action-status');

  let items = [];
  let appliedFilter = '';
  let busy = false;
  const selected = new Set();

  function updateBulkButton() {
    bulk.disabled = busy || selected.size === 0;
    bulk.textContent = selected.size ? `Complete selected (${selected.size})` : 'Complete selected';
  }

  function render() {
    list.replaceChildren();
    for (const item of items) {
      const row = document.createElement('li');
      const label = document.createElement('label');
      label.append(` ${item.description} [${item.completed ? 'done' : 'open'}]`);
      if (!item.completed) {
        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.checked = selected.has(item.id);
        checkbox.disabled = busy;
        checkbox.addEventListener('change', () => {
          if (checkbox.checked && selected.size === 100) {
            checkbox.checked = false;
            status.textContent = 'Select up to 100 action items at a time.';
            return;
          }
          if (checkbox.checked) selected.add(item.id);
          else selected.delete(item.id);
          status.textContent = '';
          updateBulkButton();
        });
        label.prepend(checkbox);
        const complete = createButton('Complete', () => completeItems([item.id], false));
        complete.disabled = busy;
        row.append(label, complete);
      } else {
        row.append(label);
      }
      list.appendChild(row);
    }
    description.disabled = add.disabled = filter.disabled = busy;
    updateBulkButton();
  }

  async function runRequest(request, failureMessage) {
    if (busy) return false;
    busy = true;
    status.textContent = '';
    render();
    try {
      await request();
      return true;
    } catch (error) {
      status.textContent = `${failureMessage} ${error.message}`;
      return false;
    } finally {
      busy = false;
      render();
    }
  }

  function listItems(completed) {
    return fetchJSON(completed ? `/action-items/?completed=${completed}` : '/action-items/');
  }

  async function applyFilter(completed) {
    const loaded = await runRequest(async () => {
      items = await listItems(completed);
      appliedFilter = completed;
      selected.clear();
    }, 'Could not load action items.');
    filter.value = appliedFilter;
    if (loaded && !items.length) status.textContent = 'No action items match this filter.';
  }

  async function completeItems(ids, useBulkEndpoint) {
    const completed = await runRequest(async () => {
      const updated = useBulkEndpoint
        ? await sendJSON('/action-items/bulk-complete', 'POST', { ids })
        : [await fetchJSON(`/action-items/${ids[0]}/complete`, { method: 'PUT' })];
      const completedById = new Map(updated.map((item) => [item.id, item]));
      items = appliedFilter === 'false'
        ? items.filter((item) => !completedById.has(item.id))
        : items.map((item) => completedById.get(item.id) ?? item);
      ids.forEach((id) => selected.delete(id));
    }, 'Could not complete the action items.');
    if (completed) status.textContent = ids.length === 1 ? 'Action item completed.' : `${ids.length} action items completed.`;
  }

  filter.addEventListener('change', () => applyFilter(filter.value));
  bulk.addEventListener('click', () => completeItems([...selected], true));
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const added = await runRequest(async () => {
      const item = await sendJSON('/action-items/', 'POST', { description: description.value });
      if (appliedFilter !== 'true') items = [...items, item];
      form.reset();
    }, 'Could not add the action item.');
    if (added) status.textContent = 'Action item added.';
  });

  applyFilter(filter.value);
}

window.addEventListener('DOMContentLoaded', () => {
  setupNotes();
  setupActionItems();
});
