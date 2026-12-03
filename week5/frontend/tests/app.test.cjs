const { deepEqual, equal, match } = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');
const { runInNewContext } = require('node:vm');

const source = readFileSync(join(__dirname, '../app.js'), 'utf8');

class Element {
  constructor() {
    this.children = [];
    this.handlers = {};
    this.value = '';
    this.textContent = '';
  }

  append(...children) { this.children.push(...children); }
  appendChild(child) { this.append(child); }
  prepend(child) { this.children.unshift(child); }
  replaceChildren() { this.children = []; }
  addEventListener(type, handler) { this.handlers[type] = handler; }
  dispatch(type) { return this.handlers[type]({ preventDefault() {} }); }
  focus() {}
}

function mount() {
  const elements = new Map();
  const requests = [];
  const element = (id) => {
    if (!elements.has(id)) elements.set(id, new Element());
    return elements.get(id);
  };

  element('note-form').reset = () => {
    element('note-title').value = '';
    element('note-content').value = '';
  };
  element('action-form').reset = () => { element('action-desc').value = ''; };

  runInNewContext(source, {
    document: { getElementById: element, createElement: () => new Element() },
    window: { confirm: () => true, addEventListener: (_type, ready) => ready() },
    fetch: (path, options) => new Promise((resolve) => {
      requests.push({ path, options, resolve });
    }),
  });

  function receive(path, method, status, data) {
    const request = requests.shift();
    equal(request?.path, path);
    equal(request?.options?.method ?? 'GET', method);
    request.resolve({
      status,
      ok: status >= 200 && status < 300,
      json: async () => {
        if (status === 204) throw new Error('No response body');
        return data;
      },
    });
    return request.options?.body && JSON.parse(request.options.body);
  }

  return { element, receive };
}

const ready = () => new Promise((resolve) => setImmediate(resolve));

test('note edits and deletions update immediately and restore the previous list on error', async () => {
  const { element, receive } = mount();
  receive('/notes/', 'GET', 200, [{ id: 1, title: 'Original', content: 'Content' }]);
  receive('/action-items/', 'GET', 200, []);
  await ready();

  const row = () => element('notes').children[0].children;
  row()[1].dispatch('click');
  element('note-title').value = 'Revised';

  const rejectedEdit = element('note-form').dispatch('submit');
  equal(row()[0].textContent, 'Revised: Content');
  deepEqual(receive('/notes/1', 'PUT', 422, { detail: 'Rejected' }), {
    title: 'Revised',
    content: 'Content',
  });
  await rejectedEdit;
  equal(row()[0].textContent, 'Original: Content');
  equal(element('note-title').value, 'Revised');
  match(element('note-status').textContent, /Rejected/);

  const acceptedEdit = element('note-form').dispatch('submit');
  receive('/notes/1', 'PUT', 200, { id: 1, title: 'Revised', content: 'Content' });
  await acceptedEdit;
  equal(row()[0].textContent, 'Revised: Content');

  const rejectedDelete = row()[2].dispatch('click');
  equal(element('notes').children.length, 0);
  receive('/notes/1', 'DELETE', 404, { detail: 'Note not found' });
  await rejectedDelete;
  equal(row()[0].textContent, 'Revised: Content');

  const acceptedDelete = row()[2].dispatch('click');
  receive('/notes/1', 'DELETE', 204);
  await acceptedDelete;
  equal(element('notes').children.length, 0);
  equal(element('note-status').textContent, 'Note deleted.');
});

test('open filter and bulk completion retain selection on failure and remove items on success', async () => {
  const { element, receive } = mount();
  const all = [
    { id: 1, description: 'First', completed: false },
    { id: 2, description: 'Second', completed: false },
    { id: 3, description: 'Done', completed: true },
  ];
  receive('/notes/', 'GET', 200, []);
  receive('/action-items/', 'GET', 200, all);
  await ready();

  const filter = element('action-filter');
  filter.value = 'false';
  const change = filter.dispatch('change');
  receive('/action-items/?completed=false', 'GET', 200, all.slice(0, 2));
  await change;
  equal(element('actions').children.length, 2);

  const bulk = element('action-bulk');
  for (const row of element('actions').children) {
    const checkbox = row.children[0].children[0];
    checkbox.checked = true;
    checkbox.dispatch('change');
  }
  equal(bulk.textContent, 'Complete selected (2)');

  const rejected = bulk.dispatch('click');
  deepEqual(receive('/action-items/bulk-complete', 'POST', 404, {
    detail: 'Action items not found: 2',
  }), { ids: [1, 2] });
  await rejected;
  equal(element('actions').children.length, 2);
  equal(bulk.textContent, 'Complete selected (2)');
  match(element('action-status').textContent, /Action items not found/);

  const accepted = bulk.dispatch('click');
  receive('/action-items/bulk-complete', 'POST', 200, all.slice(0, 2).map(
    (item) => ({ ...item, completed: true }),
  ));
  await accepted;
  equal(element('actions').children.length, 0);
  equal(bulk.disabled, true);
  equal(element('action-status').textContent, '2 action items completed.');

  filter.value = 'true';
  const showCompleted = filter.dispatch('change');
  receive('/action-items/?completed=true', 'GET', 200, all.map((item) => ({ ...item, completed: true })));
  await showCompleted;
  equal(element('actions').children.length, 3);
});
