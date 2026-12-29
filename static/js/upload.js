/* Drag-and-drop ZIP upload form enhancements */

document.addEventListener('DOMContentLoaded', () => {
  const dropZone = document.getElementById('zipDropZone');
  const fileInput = document.getElementById('projectZipInput');
  const fileLabel = document.getElementById('selectedZipLabel');
  const nameInput = document.getElementById('projectNameInput');
  const form = document.getElementById('zipUploadForm');
  const submitBtn = document.getElementById('zipSubmitBtn');

  if (!dropZone || !fileInput) return;

  const updateSelectedFile = (file) => {
    if (!file) return;
    if (fileLabel) {
      fileLabel.textContent = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
      fileLabel.classList.remove('text-muted');
      fileLabel.classList.add('fw-semibold');
    }
    if (nameInput && !nameInput.value.trim()) {
      nameInput.value = file.name.replace(/\.zip$/i, '').replace(/[_-]+/g, ' ');
    }
  };

  dropZone.addEventListener('click', () => fileInput.click());

  dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
  });

  dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('dragover');
  });

  dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    if (e.dataTransfer.files && e.dataTransfer.files.length) {
      fileInput.files = e.dataTransfer.files;
      updateSelectedFile(e.dataTransfer.files[0]);
    }
  });

  fileInput.addEventListener('change', () => {
    if (fileInput.files && fileInput.files.length) {
      updateSelectedFile(fileInput.files[0]);
    }
  });

  if (form && submitBtn) {
    form.addEventListener('submit', () => {
      submitBtn.disabled = true;
      submitBtn.textContent = 'Extracting & Running AST Scan...';
    });
  }
});
