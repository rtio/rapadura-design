// The source remains selectable when clipboard access is unavailable.
document.querySelectorAll('.example-source').forEach(source => {
  const code = source.querySelector('code');
  const status = source.querySelector('[role="status"]');
  const copy = source.querySelector('[data-copy-example]');
  copy.hidden = false;
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(code.textContent);
      status.textContent = 'HTML copied.';
    } catch {
      code.parentElement.focus();
      const range = document.createRange();
      range.selectNodeContents(code);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      status.textContent = 'HTML selected. Use your browser’s Copy command.';
    }
  });

  const download = source.querySelector('[data-download-example]');
  download.hidden = false;
  download.addEventListener('click', () => {
    const section = source.closest('.component');
    const page = new DOMParser().parseFromString(section.querySelector('iframe').srcdoc, 'text/html');
    const site = document.querySelector('link[rel="canonical"]').href;
    for (const link of page.querySelectorAll('link[rel="stylesheet"]')) {
      link.href = new URL(link.getAttribute('href'), site).href;
    }
    const file = new Blob(['<!doctype html>\n', page.documentElement.outerHTML], {type: 'text/html'});
    const url = URL.createObjectURL(file);
    const link = document.createElement('a');
    link.href = url;
    link.download = section.querySelector('h2').id + '.html';
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
});
