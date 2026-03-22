/* main.js — Upload page logic */

const dropZone   = document.getElementById('dropZone');
const imageInput = document.getElementById('imageInput');
const previewWrap= document.getElementById('previewWrap');
const previewImg = document.getElementById('previewImg');
const clearBtn   = document.getElementById('clearBtn');
const submitBtn  = document.getElementById('submitBtn');
const uploadForm = document.getElementById('uploadForm');
const toast      = document.getElementById('toast');
const styleCards = document.querySelectorAll('.style-card');

// ── Style card selection ──────────────────────────────────────────────────
styleCards.forEach(card => {
  card.addEventListener('click', () => {
    styleCards.forEach(c => c.classList.remove('active'));
    card.classList.add('active');
    card.querySelector('input[type=radio]').checked = true;
  });
});

// ── Drop zone click ───────────────────────────────────────────────────────
dropZone.addEventListener('click', () => imageInput.click());

// ── Drag & drop ───────────────────────────────────────────────────────────
dropZone.addEventListener('dragover', e => {
  e.preventDefault();
  dropZone.classList.add('drag-over');
});
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag-over'));
dropZone.addEventListener('drop', e => {
  e.preventDefault();
  dropZone.classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (file) handleFile(file);
});

// ── File input change ─────────────────────────────────────────────────────
imageInput.addEventListener('change', () => {
  if (imageInput.files[0]) handleFile(imageInput.files[0]);
});

// ── Handle selected file ──────────────────────────────────────────────────
function handleFile(file) {
  const allowed = ['image/png','image/jpeg','image/webp','image/bmp'];
  if (!allowed.includes(file.type)) {
    showToast('Unsupported file type. Use PNG, JPG, WEBP, or BMP.');
    return;
  }
  if (file.size > 10 * 1024 * 1024) {
    showToast('File is too large. Max size is 10 MB.');
    return;
  }

  // Transfer to real input if dropped
  const dt = new DataTransfer();
  dt.items.add(file);
  imageInput.files = dt.files;

  const reader = new FileReader();
  reader.onload = e => {
    previewImg.src = e.target.result;
    previewWrap.classList.remove('hidden');
    dropZone.classList.add('hidden');
    submitBtn.disabled = false;
    hideToast();
  };
  reader.readAsDataURL(file);
}

// ── Clear selection ───────────────────────────────────────────────────────
clearBtn.addEventListener('click', () => {
  imageInput.value = '';
  previewImg.src   = '';
  previewWrap.classList.add('hidden');
  dropZone.classList.remove('hidden');
  submitBtn.disabled = true;
});

// ── Form submit ───────────────────────────────────────────────────────────
uploadForm.addEventListener('submit', async e => {
  e.preventDefault();

  if (!imageInput.files[0]) {
    showToast('Please select an image first.');
    return;
  }

  // Show loader
  submitBtn.querySelector('.btn-text').classList.add('hidden');
  submitBtn.querySelector('.btn-loader').classList.remove('hidden');
  submitBtn.disabled = true;

  const formData = new FormData(uploadForm);

  try {
    const res = await fetch('/cartoonify', { method: 'POST', body: formData });

    if (res.redirected || res.ok) {
      // If server returned HTML (result page), replace document
      const html = await res.text();
      if (res.headers.get('content-type')?.includes('text/html')) {
        document.open();
        document.write(html);
        document.close();
        // Update URL without reload
        window.history.pushState({}, '', '/cartoonify');
        return;
      }
    }

    // JSON error response
    const data = await res.json().catch(() => ({ error: 'Unexpected server error.' }));
    showToast(data.error || 'Something went wrong.');
  } catch (err) {
    showToast('Network error. Please try again.');
  } finally {
    submitBtn.querySelector('.btn-text').classList.remove('hidden');
    submitBtn.querySelector('.btn-loader').classList.add('hidden');
    submitBtn.disabled = false;
  }
});

// ── Toast helpers ─────────────────────────────────────────────────────────
function showToast(msg, type = 'error') {
  toast.textContent = msg;
  toast.className   = `toast ${type}`;
  toast.classList.remove('hidden');
}
function hideToast() {
  toast.classList.add('hidden');
}
