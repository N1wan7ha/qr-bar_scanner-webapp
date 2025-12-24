const form = document.getElementById('decodeForm');
const decodeBtn = document.getElementById('decodeBtn');
const statusEl = document.getElementById('status');
const resultsEmpty = document.getElementById('resultsEmpty');
const resultsList = document.getElementById('resultsList');

function setStatus(text) {
  statusEl.textContent = text || '';
}

function clearResults() {
  resultsList.innerHTML = '';
  resultsList.classList.add('d-none');
  resultsEmpty.classList.remove('d-none');
}

function showResults(results) {
  resultsList.innerHTML = '';

  if (!results || results.length === 0) {
    resultsList.classList.add('d-none');
    resultsEmpty.classList.remove('d-none');
    resultsEmpty.textContent = 'No QR code or barcode found.';
    return;
  }

  resultsEmpty.classList.add('d-none');
  resultsList.classList.remove('d-none');

  for (const r of results) {
    const li = document.createElement('li');
    li.className = 'list-group-item';

    const type = document.createElement('div');
    type.className = 'fw-semibold';
    type.textContent = r.type || 'UNKNOWN';

    const data = document.createElement('pre');
    data.className = 'mb-0 mt-1';
    data.style.whiteSpace = 'pre-wrap';
    data.textContent = r.data ?? '';

    li.appendChild(type);
    li.appendChild(data);
    resultsList.appendChild(li);
  }
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  clearResults();

  const fileInput = document.getElementById('image');
  const file = fileInput.files?.[0];
  if (!file) {
    setStatus('Select an image first.');
    return;
  }

  decodeBtn.disabled = true;
  setStatus('Decoding...');

  try {
    const fd = new FormData();
    fd.append('image', file);

    const res = await fetch('/api/decode', {
      method: 'POST',
      body: fd,
    });

    const payload = await res.json().catch(() => ({}));

    if (!res.ok) {
      const msg = payload?.error || 'Decode failed.';
      setStatus(msg);
      return;
    }

    setStatus('Done.');
    showResults(payload.results);
  } catch (err) {
    setStatus('Network or server error.');
  } finally {
    decodeBtn.disabled = false;
  }
});

clearResults();
