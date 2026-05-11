if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker
      .register("service-worker.js")
      .then((registration) => {
        registration.update();
      })
      .catch(() => {
        // The website still works if a browser blocks service workers locally.
      });
  });
}

function connectFolderButton(id, endpoint = "/open-folder") {
  const button = document.getElementById(id);

  if (!button) {
    return;
  }

  button.addEventListener("click", async () => {
    const originalText = button.textContent;
    button.textContent = "Opening folder...";
    button.disabled = true;

    try {
      const response = await fetch(endpoint);

      if (!response.ok) {
        throw new Error("Folder bridge unavailable");
      }

      button.textContent = "Folder opened";
    } catch {
      button.textContent = "Use desktop launcher";
    } finally {
      window.setTimeout(() => {
        button.textContent = originalText;
        button.disabled = false;
      }, 1800);
    }
  });
}

connectFolderButton("open-folder-link");
connectFolderButton("open-shared-folder-button", "/open-uploads");

const fileInput = document.getElementById("file-input");
const chooseFilesButton = document.getElementById("choose-files-button");
const dropZone = document.getElementById("drop-zone");
const fileStatus = document.getElementById("file-status");
const fileList = document.getElementById("file-list");

function formatFileSize(bytes) {
  if (bytes < 1024) {
    return `${bytes} B`;
  }

  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }

  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

async function loadSharedFiles() {
  if (!fileList || !fileStatus) {
    return;
  }

  try {
    const response = await fetch("/files");
    const data = await response.json();
    const files = data.files || [];

    fileList.innerHTML = "";
    fileStatus.textContent = files.length
      ? `${files.length} shared file${files.length === 1 ? "" : "s"}`
      : "No files stored in the database yet.";

    files.forEach((file) => {
      const item = document.createElement("div");
      const link = document.createElement("a");
      const size = document.createElement("span");

      item.className = "file-item";
      link.href = file.url;
      link.textContent = file.name;
      link.target = "_blank";
      size.textContent = formatFileSize(file.size);

      item.append(link, size);
      fileList.append(item);
    });
  } catch {
    fileStatus.textContent = "Start with the desktop launcher to share files.";
  }
}

async function uploadFiles(files) {
  if (!files.length || !fileStatus) {
    return;
  }

  const formData = new FormData();

  Array.from(files).forEach((file) => {
    formData.append("files", file, file.name);
  });

  fileStatus.textContent = "Sharing files...";

  try {
    const response = await fetch("/upload", {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      throw new Error("Upload failed");
    }

    const data = await response.json();
    const count = data.files ? data.files.length : 0;
    fileStatus.textContent = `${count} file${count === 1 ? "" : "s"} shared.`;
    await loadSharedFiles();
  } catch {
    fileStatus.textContent = "Could not share files. Open the site with the desktop launcher.";
  }
}

if (chooseFilesButton && fileInput) {
  chooseFilesButton.addEventListener("click", () => fileInput.click());
  fileInput.addEventListener("change", () => uploadFiles(fileInput.files));
}

const openFolderButton = document.getElementById("open-folder-button");

if (openFolderButton && fileInput) {
  openFolderButton.addEventListener("click", () => {
    document.getElementById("files")?.scrollIntoView({ behavior: "smooth" });
    fileInput.click();
  });
}

if (dropZone) {
  ["dragenter", "dragover"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (event) => {
      event.preventDefault();
      dropZone.classList.add("is-dragging");
    });
  });

  ["dragleave", "drop"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (event) => {
      event.preventDefault();
      dropZone.classList.remove("is-dragging");
    });
  });

  dropZone.addEventListener("drop", (event) => {
    uploadFiles(event.dataTransfer.files);
  });
}

loadSharedFiles();
