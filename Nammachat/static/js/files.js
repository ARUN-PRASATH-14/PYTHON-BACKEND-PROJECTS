const FileHandler = {
  selectedAttachment: null,

  initDragAndDrop(targetArea, dragOverlay, onFileUploaded) {
    if (!targetArea || !dragOverlay) return;

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
      targetArea.addEventListener(eventName, (e) => {
        e.preventDefault();
        e.stopPropagation();
      }, false);
    });

    ['dragenter', 'dragover'].forEach(eventName => {
      targetArea.addEventListener(eventName, () => {
        dragOverlay.classList.add('active');
      }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
      targetArea.addEventListener(eventName, () => {
        dragOverlay.classList.remove('active');
      }, false);
    });

    targetArea.addEventListener('drop', (e) => {
      const dt = e.dataTransfer;
      const files = dt.files;
      if (files && files.length > 0) {
        this.uploadFile(files[0], onFileUploaded);
      }
    });
  },

  async uploadFile(file, callback) {
    const formData = new FormData();
    formData.append("file", file);

    const toastContainer = document.getElementById("toast-container");
    const showToast = (msg, type) => {
      if (!toastContainer) return;
      const div = document.createElement("div");
      div.className = `toast toast-${type}`;
      div.innerHTML = `<i class="fas ${type === 'error' ? 'fa-exclamation-circle' : 'fa-check-circle'}"></i> <span>${msg}</span>`;
      toastContainer.appendChild(div);
      setTimeout(() => div.remove(), 4000);
    };

    showToast(`Uploading ${file.name}...`, "info");

    try {
      const res = await Auth.fetchWithAuth("/api/files/upload", {
        method: "POST",
        body: formData
      });

      if (!res.ok) {
        const errorData = await res.json();
        showToast(errorData.detail || "Upload failed", "error");
        return;
      }

      const metadata = await res.json();
      showToast("File uploaded successfully!", "success");
      
      this.selectedAttachment = {
        file_id: metadata.file_id,
        original_name: metadata.original_name,
        file_url: metadata.file_url,
        file_type: metadata.file_type,
        file_size_formatted: metadata.file_size_formatted
      };

      if (callback) callback(this.selectedAttachment);
    } catch (err) {
      console.error("File upload error:", err);
      showToast("An error occurred during file upload", "error");
    }
  },

  clearAttachment() {
    this.selectedAttachment = null;
  }
};
