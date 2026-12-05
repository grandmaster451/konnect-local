const bridge = 'http://127.0.0.1:8765';
const demoUrl = bridge + '/demo';
const status = document.getElementById('status');
const open = document.getElementById('open');
const capture = document.getElementById('capture');
const checks = document.getElementById('checks');
const labels = {
  main_heading: 'Main heading',
  submit_button: 'Primary button',
  labelled_input: 'Labelled input',
};

async function request(path, init) {
  const response = await fetch(bridge + path, { signal: AbortSignal.timeout(2500), ...init });
  if (!response.ok) throw new Error('The local bridge rejected the request.');
  return await response.json();
}

function show(snapshot) {
  checks.replaceChildren();
  if (!snapshot) return;
  for (const [key, title] of Object.entries(labels)) {
    const label = document.createElement('dt');
    const result = document.createElement('dd');
    label.textContent = title;
    result.textContent = snapshot[key] ? 'Pass' : 'Missing';
    checks.append(label, result);
  }
}

async function refresh() {
  try {
    show((await request('/snapshot')).snapshot);
    status.textContent = 'Local bridge ready.';
  } catch {
    status.textContent = 'Start the bridge with python3 bridge.py.';
  }
}

open.addEventListener('click', async () => {
  try {
    await chrome.tabs.create({ url: demoUrl });
  } catch {
    status.textContent = 'Could not open the demo page.';
  }
});

capture.addEventListener('click', async () => {
  capture.disabled = true;
  try {
    const [tab] = await chrome.tabs.query({ url: demoUrl });
    if (tab?.id === undefined) {
      status.textContent = 'Open the demo page first.';
      return;
    }
    const snapshot = await chrome.tabs.sendMessage(tab.id, { type: 'konnect-fixture-checks' });
    const result = await request('/snapshot', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(snapshot),
    });
    show(result.snapshot);
    status.textContent = 'Checks captured.';
  } catch {
    status.textContent = 'Capture failed. Check the bridge and reload the demo page.';
  } finally {
    capture.disabled = false;
  }
});

void refresh();
