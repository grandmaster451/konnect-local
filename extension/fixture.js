if (location.origin === 'http://127.0.0.1:8765' && location.pathname === '/demo') {
  chrome.runtime.onMessage.addListener((message, sender, respond) => {
    if (sender.id !== chrome.runtime.id || message?.type !== 'konnect-fixture-checks') return;
    const fixture = document.querySelector('[data-konnect-fixture]');
    if (!fixture) return;
    respond({
      main_heading: Boolean(fixture.querySelector('h1')?.textContent.trim()),
      submit_button: Boolean(fixture.querySelector('button#primary-action[type="button"]')),
      labelled_input: Boolean(fixture.querySelector('input#project-name') &&
        fixture.querySelector('label[for="project-name"]')?.textContent.trim()),
    });
  });
}
