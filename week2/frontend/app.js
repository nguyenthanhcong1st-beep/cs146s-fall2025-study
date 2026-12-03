const noteInput = document.querySelector('#text');
const saveNote = document.querySelector('#save_note');
const extractButton = document.querySelector('#extract');
const llmButton = document.querySelector('#extract-llm');
const items = document.querySelector('#items');
const itemsStatus = document.querySelector('#items-status');
const listButton = document.querySelector('#list-notes');
const notes = document.querySelector('#saved-notes');
const notesStatus = document.querySelector('#notes-status');

async function requestJson(url, body) {
  const options = body === undefined ? {} : {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  };
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) {
    throw new Error(typeof data.detail === 'string' ? data.detail : 'Request failed.');
  }
  return data;
}

function createChecklistItem(item) {
  const label = document.createElement('label');
  label.className = 'item';
  const checkbox = document.createElement('input');
  checkbox.type = 'checkbox';
  const text = document.createElement('span');
  // User notes and model output are displayed as text, even when they contain markup.
  text.textContent = item.text;
  label.append(checkbox, text);

  checkbox.addEventListener('change', async () => {
    const done = checkbox.checked;
    checkbox.disabled = true;
    try {
      await requestJson('/action-items/' + item.id + '/done', { done });
    } catch (error) {
      checkbox.checked = !done;
      itemsStatus.textContent = 'Could not update item. ' + error.message;
    } finally {
      checkbox.disabled = false;
    }
  });
  return label;
}

async function extract(url, status) {
  const text = noteInput.value.trim();
  if (!text) {
    itemsStatus.textContent = 'Enter a note first.';
    noteInput.focus();
    return;
  }
  extractButton.disabled = true;
  llmButton.disabled = true;
  items.replaceChildren();
  itemsStatus.textContent = status;
  try {
    const result = await requestJson(url, { text, save_note: saveNote.checked });
    items.replaceChildren(...result.items.map(createChecklistItem));
    itemsStatus.textContent = result.items.length
      ? result.items.length + ' action item(s) found.'
      : 'No action items found.';
  } catch (error) {
    itemsStatus.textContent = error.message;
  } finally {
    extractButton.disabled = false;
    llmButton.disabled = false;
  }
}

extractButton.addEventListener('click', () => extract('/action-items/extract', 'Extracting...'));
llmButton.addEventListener('click', () => extract('/action-items/extract-llm', 'Extracting with Ollama...'));

listButton.addEventListener('click', async () => {
  listButton.disabled = true;
  notesStatus.textContent = 'Loading notes...';
  try {
    const savedNotes = await requestJson('/notes');
    notes.replaceChildren(...savedNotes.map(note => {
      const entry = document.createElement('li');
      entry.className = 'note';
      entry.textContent = note.content;
      return entry;
    }));
    notesStatus.textContent = savedNotes.length ? '' : 'No saved notes.';
  } catch (error) {
    notesStatus.textContent = 'Could not list notes. ' + error.message;
  } finally {
    listButton.disabled = false;
  }
});
