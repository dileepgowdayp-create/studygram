/**
 * Video Upload & AI Verification UI Handler
 */

document.addEventListener("studygram:ready", (event) => {
  const sg = window.StudyGram;
  const user = event.detail.user;
  const form = document.getElementById("upload-form");
  const alertBox = document.getElementById("upload-alert");
  const resultBox = document.getElementById("upload-result-box");
  const fileInput = document.getElementById("video_file");
  const previewVideo = document.getElementById("video-preview");
  const placeholder = document.getElementById("video-preview-placeholder");
  const fileHint = document.getElementById("file-info-hint");
  const progressBox = document.getElementById("upload-progress-box");
  const progressFill = document.getElementById("upload-progress-fill");
  const progressPct = document.getElementById("upload-progress-pct");
  const uploadBtn = document.getElementById("upload-btn");

  const MAX_BYTES = 50 * 1024 * 1024;
  const ALLOWED_EXT = ["mp4", "webm"];

  if (!user) {
    alertBox.innerHTML = `You must <a href="/login.html">log in as a student</a> to upload educational videos.`;
    alertBox.classList.remove("hidden");
  }

  fileInput.addEventListener("change", () => {
    alertBox.classList.add("hidden");
    const file = fileInput.files[0];
    if (!file) return;

    const ext = file.name.split(".").pop().toLowerCase();
    if (!ALLOWED_EXT.includes(ext)) {
      alertBox.textContent = "Unsupported file format. Please choose an .mp4 or .webm video.";
      alertBox.classList.remove("hidden");
      fileInput.value = "";
      previewVideo.classList.add("hidden");
      placeholder.classList.remove("hidden");
      return;
    }

    if (file.size > MAX_BYTES) {
      alertBox.textContent = "File exceeds the 50 MB limit. Please upload a shorter clip.";
      alertBox.classList.remove("hidden");
      fileInput.value = "";
      previewVideo.classList.add("hidden");
      placeholder.classList.remove("hidden");
      return;
    }

    const sizeMb = (file.size / (1024 * 1024)).toFixed(2);
    fileHint.textContent = `Selected: ${file.name} (${sizeMb} MB)`;
    previewVideo.src = URL.createObjectURL(file);
    previewVideo.classList.remove("hidden");
    placeholder.classList.add("hidden");
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    alertBox.classList.add("hidden");
    resultBox.classList.add("hidden");

    if (!sg.getUser()) {
      alertBox.innerHTML = `Please <a href="/login.html">log in</a> before uploading.`;
      alertBox.classList.remove("hidden");
      return;
    }

    const file = fileInput.files[0];
    const title = document.getElementById("title").value.trim();
    const subject = document.getElementById("subject_category").value;
    const hashtags = document.getElementById("hashtags").value.trim();
    const description = document.getElementById("description").value.trim();
    const transcript = document.getElementById("transcript").value.trim();

    if (!file || !title || !subject || !hashtags || !description) {
      alertBox.textContent = "Please fill out all required fields and choose a video file.";
      alertBox.classList.remove("hidden");
      return;
    }

    const formData = new FormData();
    formData.append("video_file", file);
    formData.append("title", title);
    formData.append("subject_category", subject);
    formData.append("hashtags", hashtags);
    formData.append("description", description);
    formData.append("transcript", transcript);

    const csrf = await sg.ensureCsrfToken();

    uploadBtn.disabled = true;
    uploadBtn.textContent = "Uploading...";
    progressBox.classList.remove("hidden");
    progressFill.style.width = "0%";
    progressPct.textContent = "0%";

    const xhr = new XMLHttpRequest();
    xhr.open("POST", "/api/videos/upload", true);
    xhr.withCredentials = true;
    if (csrf) {
      xhr.setRequestHeader("X-CSRFToken", csrf);
    }

    xhr.upload.addEventListener("progress", (ev) => {
      if (ev.lengthComputable) {
        const pct = Math.round((ev.loaded / ev.total) * 100);
        progressFill.style.width = `${pct}%`;
        progressPct.textContent = `${pct}%`;
      }
    });

    xhr.onload = () => {
      uploadBtn.disabled = false;
      uploadBtn.textContent = "Upload & Run AI Verification";

      let res = {};
      try {
        res = JSON.parse(xhr.responseText || "{}");
      } catch (_err) {
        res = { error: "Unexpected response from server." };
      }

      if (xhr.status >= 200 && xhr.status < 300) {
        const video = res.video || {};
        const confPct = Math.round((video.ai_confidence_score || 0) * 100);
        let explanation =
          "Your video passed educational verification and is now live in the Study Feed!";
        if (video.status === "PENDING_REVIEW") {
          explanation =
            "Our AI classifier marked this video as uncertain. An administrator will review it before publishing.";
        } else if (video.status === "REJECTED") {
          explanation =
            "This upload was classified as non-educational content and will not appear in the public feed.";
        }

        resultBox.innerHTML = `
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px;">
            <h3 style="margin:0;">Upload &amp; AI Classification Result</h3>
            ${sg.statusBadge(video.status)}
          </div>
          <p style="margin:0 0 8px;">${sg.escapeHtml(explanation)}</p>
          <p class="form-hint" style="margin:0 0 14px;">
            AI Prediction: <strong>${sg.escapeHtml(video.ai_prediction || "N/A")}</strong>
            • Confidence Score: <strong>${confPct}%</strong>
          </p>
          <div style="display:flex;gap:10px;flex-wrap:wrap;">
            <a href="/video.html?id=${encodeURIComponent(video.id)}" class="btn btn-primary btn-sm">View Video Page</a>
            <a href="/profile.html" class="btn btn-secondary btn-sm">Go to My Profile</a>
          </div>
        `;
        resultBox.classList.remove("hidden");
        form.reset();
        previewVideo.classList.add("hidden");
        placeholder.classList.remove("hidden");
        sg.showToast("Video uploaded and analyzed!", "success");
      } else {
        alertBox.textContent = res.error || res.message || `Upload failed (${xhr.status}).`;
        alertBox.classList.remove("hidden");
      }
    };

    xhr.onerror = () => {
      uploadBtn.disabled = false;
      uploadBtn.textContent = "Upload & Run AI Verification";
      alertBox.textContent = "Network error while uploading video.";
      alertBox.classList.remove("hidden");
    };

    xhr.send(formData);
  });
});
