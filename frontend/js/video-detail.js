/**
 * Video Details, Comments, Follow, and Report Page Handler
 */

document.addEventListener("studygram:ready", async (event) => {
  const sg = window.StudyGram;
  const user = event.detail.user;
  const container = document.getElementById("video-detail-container");
  const params = new URLSearchParams(window.location.search);
  const videoId = params.get("id");

  if (!videoId) {
    container.innerHTML = `
      <div class="empty-state">
        <h3>No Video Selected</h3>
        <p>Choose a video from the Study Feed or Explore page.</p>
        <a href="/feed.html" class="btn btn-primary">Go to Study Feed</a>
      </div>
    `;
    return;
  }

  async function loadDetails() {
    try {
      const data = await sg.apiFetch(`/api/videos/${encodeURIComponent(videoId)}`);
      const video = data.video;
      const comments = data.comments || [];
      const streamUrl = video.video_url || `/api/videos/${video.id}/stream`;

      container.innerHTML = `
        <div class="video-post-card" style="margin-bottom:24px;">
          <div class="video-post-header">
            <a href="/profile.html?user_id=${encodeURIComponent(video.creator_id)}" class="creator-meta" style="text-decoration:none;">
              <img class="creator-avatar" src="${sg.escapeHtml(video.creator_avatar || "/assets/default-avatar.svg")}" alt="${sg.escapeHtml(video.creator_name)}">
              <div>
                <div class="creator-name">${sg.escapeHtml(video.creator_name)}</div>
                <div class="creator-sub">${sg.escapeHtml(video.creator_college || "Student")} • ${sg.formatDate(video.created_at)}</div>
              </div>
            </a>
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
              <span class="badge badge-purple">${sg.escapeHtml(video.subject_category)}</span>
              ${sg.statusBadge(video.status)}
              ${
                user && user.id !== video.creator_id
                  ? `<button type="button" id="detail-follow-btn" class="btn btn-sm ${video.is_following_creator ? "btn-primary" : "btn-outline"}">
                      ${video.is_following_creator ? "Following" : "Follow Creator"}
                    </button>`
                  : ""
              }
            </div>
          </div>

          <div class="video-player-shell landscape">
            <video id="detail-video-el" src="${sg.escapeHtml(streamUrl)}" controls preload="metadata" playsinline></video>
          </div>

          <div class="video-action-bar">
            <div class="video-action-group">
              <button type="button" id="detail-like-btn" class="action-btn ${video.is_liked ? "active" : ""}">
                <span>${video.is_liked ? "Liked" : "Like"}</span>
                <span id="detail-like-count">${video.like_count ?? 0}</span>
              </button>
              <button type="button" id="detail-save-btn" class="action-btn ${video.is_saved ? "active" : ""}">
                ${video.is_saved ? "Saved" : "Save"}
              </button>
              <button type="button" id="detail-share-btn" class="action-btn">Share</button>
            </div>
            ${
              user && user.id !== video.creator_id
                ? `<button type="button" id="toggle-report-btn" class="btn btn-outline btn-sm">Report Post</button>`
                : ""
            }
          </div>

          <div class="video-post-body">
            <h1 class="video-post-title" style="font-size:1.35rem;">${sg.escapeHtml(video.title)}</h1>
            <p class="video-post-desc">${sg.escapeHtml(video.description)}</p>
            ${
              video.transcript
                ? `<details style="margin:10px 0;"><summary style="cursor:pointer;font-weight:600;color:var(--purple-700);">View Captions / Transcript</summary><p class="page-subtitle" style="margin-top:8px;">${sg.escapeHtml(video.transcript)}</p></details>`
                : ""
            }
            ${sg.renderHashtags(video.hashtags)}

            <form id="report-form" class="card hidden" style="margin-top:16px;background:var(--bg-page);">
              <h4 style="margin:0 0 8px;">Report This Video for Admin Review</h4>
              <div class="form-group">
                <input type="text" class="form-control" id="report-reason" required placeholder="Reason (e.g., off-topic, spam, inappropriate)">
              </div>
              <button type="submit" class="btn btn-danger btn-sm">Submit Report</button>
            </form>
          </div>
        </div>

        <section class="card">
          <h2 style="margin-top:0;font-size:1.2rem;">Discussion Comments (${comments.length})</h2>
          ${
            user
              ? `<form id="comment-form" style="margin-bottom:20px;">
                  <div class="form-group">
                    <textarea class="form-textarea" id="comment-input" rows="2" required maxlength="500" placeholder="Ask a doubt or share a study note..."></textarea>
                  </div>
                  <button type="submit" class="btn btn-primary btn-sm">Post Comment</button>
                </form>`
              : `<p class="page-subtitle" style="margin-bottom:16px;"><a href="/login.html">Log in</a> to join the discussion.</p>`
          }
          <div id="comments-list">
            ${
              comments.length
                ? comments
                    .map(
                      (c) => `
                  <div class="comment-item">
                    <div>
                      <strong>${sg.escapeHtml(c.author_name)}</strong>
                      <span class="creator-sub" style="margin-left:8px;">${sg.formatDate(c.created_at)}</span>
                      <p style="margin:6px 0 0;color:var(--text-secondary);">${sg.escapeHtml(c.content)}</p>
                    </div>
                    ${
                      user && user.id === c.user_id
                        ? `<button type="button" class="btn btn-outline btn-sm delete-comment-btn" data-comment-id="${c.id}">Delete</button>`
                        : ""
                    }
                  </div>
                `
                    )
                    .join("")
                : `<p class="page-subtitle">No comments yet. Start the study discussion!</p>`
            }
          </div>
        </section>
      `;

      // Watch duration tracking
      const videoEl = document.getElementById("detail-video-el");
      let startTs = null;
      let elapsed = 0;
      const sendWatch = () => {
        if (startTs) {
          elapsed += (Date.now() - startTs) / 1000;
          startTs = null;
        }
        if (user && elapsed >= 2) {
          const sec = Math.round(elapsed);
          elapsed = 0;
          sg.apiFetch(`/api/videos/${video.id}/watch`, {
            method: "POST",
            body: JSON.stringify({ watch_duration_seconds: sec }),
          }).catch(() => {});
        }
      };
      videoEl.addEventListener("play", () => (startTs = Date.now()));
      videoEl.addEventListener("pause", sendWatch);
      videoEl.addEventListener("ended", sendWatch);

      document.getElementById("detail-like-btn").addEventListener("click", async () => {
        if (!user) return sg.showToast("Please log in to like videos.", "warning");
        try {
          const res = await sg.apiFetch(`/api/videos/${video.id}/like`, { method: "POST" });
          const btn = document.getElementById("detail-like-btn");
          btn.classList.toggle("active", res.liked);
          btn.querySelector("span:first-child").textContent = res.liked ? "Liked" : "Like";
          document.getElementById("detail-like-count").textContent = res.like_count;
        } catch (err) {
          sg.showToast(err.message, "error");
        }
      });

      document.getElementById("detail-save-btn").addEventListener("click", async () => {
        if (!user) return sg.showToast("Please log in to save videos.", "warning");
        try {
          const res = await sg.apiFetch(`/api/videos/${video.id}/save`, { method: "POST" });
          const btn = document.getElementById("detail-save-btn");
          btn.classList.toggle("active", res.saved);
          btn.textContent = res.saved ? "Saved" : "Save";
          sg.showToast(res.saved ? "Video saved!" : "Removed from saved.", "success");
        } catch (err) {
          sg.showToast(err.message, "error");
        }
      });

      document.getElementById("detail-share-btn").addEventListener("click", () => {
        sg.shareVideo(video.id, video.title);
      });

      const followBtn = document.getElementById("detail-follow-btn");
      if (followBtn) {
        followBtn.addEventListener("click", async () => {
          try {
            const res = await sg.apiFetch(`/api/users/${video.creator_id}/follow`, { method: "POST" });
            followBtn.textContent = res.following ? "Following" : "Follow Creator";
            followBtn.classList.toggle("btn-primary", res.following);
            followBtn.classList.toggle("btn-outline", !res.following);
          } catch (err) {
            sg.showToast(err.message, "error");
          }
        });
      }

      const toggleReport = document.getElementById("toggle-report-btn");
      const reportForm = document.getElementById("report-form");
      if (toggleReport && reportForm) {
        toggleReport.addEventListener("click", () => reportForm.classList.toggle("hidden"));
        reportForm.addEventListener("submit", async (e) => {
          e.preventDefault();
          const reason = document.getElementById("report-reason").value.trim();
          if (!reason) return;
          try {
            await sg.apiFetch(`/api/videos/${video.id}/report`, {
              method: "POST",
              body: JSON.stringify({ reason }),
            });
            sg.showToast("Report submitted for administrator review.", "success");
            reportForm.classList.add("hidden");
            reportForm.reset();
          } catch (err) {
            sg.showToast(err.message, "error");
          }
        });
      }

      const commentForm = document.getElementById("comment-form");
      if (commentForm) {
        commentForm.addEventListener("submit", async (e) => {
          e.preventDefault();
          const content = document.getElementById("comment-input").value.trim();
          if (!content) return;
          try {
            await sg.apiFetch(`/api/videos/${video.id}/comments`, {
              method: "POST",
              body: JSON.stringify({ content }),
            });
            sg.showToast("Comment posted!", "success");
            loadDetails();
          } catch (err) {
            sg.showToast(err.message, "error");
          }
        });
      }

      document.querySelectorAll(".delete-comment-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
          try {
            await sg.apiFetch(`/api/comments/${btn.dataset.commentId}`, { method: "DELETE" });
            sg.showToast("Comment deleted.", "success");
            loadDetails();
          } catch (err) {
            sg.showToast(err.message, "error");
          }
        });
      });
    } catch (err) {
      container.innerHTML = `
        <div class="empty-state">
          <h3>Could Not Load Video</h3>
          <p>${sg.escapeHtml(err.message)}</p>
          <a href="/feed.html" class="btn btn-primary">Back to Study Feed</a>
        </div>
      `;
    }
  }

  loadDetails();
});
