async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

let activeNoteQuery = '';
let latestNotesRequest = 0;

async function loadNotes(query = activeNoteQuery) {
  activeNoteQuery = query;
  const request = ++latestNotesRequest;
  const list = document.getElementById('notes');
  const status = document.getElementById('note-search-status');
  const url = query ? `/notes/search/?${new URLSearchParams({ q: query })}` : '/notes/';
  status.textContent = '';

  try {
    const notes = await fetchJSON(url);
    if (request !== latestNotesRequest) return;

    const rows = notes.map((note) => {
      const row = document.createElement('li');
      row.textContent = `${note.title}: ${note.content}`;
      return row;
    });
    list.replaceChildren(...rows);
    if (query && notes.length === 0) status.textContent = 'No matching notes.';
  } catch {
    if (request !== latestNotesRequest) return;
    list.replaceChildren();
    status.textContent = 'Could not load notes. Try again.';
  }
}

async function loadActions() {
  const list = document.getElementById('actions');
  list.innerHTML = '';
  const items = await fetchJSON('/action-items/');
  for (const a of items) {
    const li = document.createElement('li');
    li.textContent = `${a.description} [${a.completed ? 'done' : 'open'}]`;
    if (!a.completed) {
      const btn = document.createElement('button');
      btn.textContent = 'Complete';
      btn.onclick = async () => {
        await fetchJSON(`/action-items/${a.id}/complete`, { method: 'PUT' });
        loadActions();
      };
      li.appendChild(btn);
    }
    list.appendChild(li);
  }
}

window.addEventListener('DOMContentLoaded', () => {
  const searchForm = document.getElementById('note-search-form');
  const searchInput = document.getElementById('note-search');
  searchForm.addEventListener('submit', (event) => {
    event.preventDefault();
    loadNotes(searchInput.value.trim());
  });
  searchForm.addEventListener('reset', () => loadNotes(''));

  document.getElementById('note-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const title = document.getElementById('note-title').value;
    const content = document.getElementById('note-content').value;
    await fetchJSON('/notes/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, content }),
    });
    e.target.reset();
    loadNotes();
  });

  document.getElementById('action-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const description = document.getElementById('action-desc').value;
    await fetchJSON('/action-items/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ description }),
    });
    e.target.reset();
    loadActions();
  });

  loadNotes();
  loadActions();
});
