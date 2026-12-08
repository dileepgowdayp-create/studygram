/**
 * Home Study Feed Handler
 * Displays vertical approved educational video posts, tracks watch duration,
 * and handles Like, Save, Share, and Follow actions.
 */

document.addEventListener("studygram:ready", (event) => {
  const sg = window.StudyGram;
  const user = event.detail.user;
  const feedStream = document.getElementById("feed-stream");
  const sidebarSummary = document.getElementById("sidebar-user-summary");
  const sidebarActions = document.getElementById("sidebar-user-actions");
  const sidebarTopics = document.getElementById("sidebar-topics");

  let activeMode = "recommended";

  if (user) {
    sidebarSummary.innerHTML = `
      <strong>${sg.escapeHtml(user.full_name)}</strong><br>
      ${sg.escapeHtml(user.domain_name || "Student")} • ${sg.escapeHtml(user.year_of_study || "")}
    `;
    sidebarActions.innerHTML = `
      <a href="/profile.html" class="btn btn-secondary btn-sm">View Profile</a>
      <a href="/communities.html" class="btn btn-outline btn-sm">My Communities</a>
    `;
  }

  async function loadSidebarTopics() {
    try {
      const data = await sg.apiFetch("/api/topics");
      const topics = (data.topics || []).slice(0, 10);
      if (!topics.length) {
        sidebarTopics.innerHTML = `<span class="form-hint">No topics found yet.</span>`;
        return;
      }
      sidebarTopics.innerHTML = topics
        .map(
          (t) =>
            `<a href="/explore.html?q=${encodeURIComponent(t.name)}" class="chip">${sg.escapeHtml(t.name)}</a>`
        )
        .join("");
    } catch (_err) {
      sidebarTopics.innerHTML = `<span class="form-hint">Connect backend to load trending topics.</span>`;
    }
  }

  function renderPostCard(video) {
    const avatar = video.creator_avatar || "/assets/default-avatar.svg";
    const streamUrl = video.video_url || `/api/videos/${video.id}/stream`;

    return `
      <article class="video-post-card" data-video-id="${video.id}">
        <div class="video-post-header">
          <a href="/profile.html?user_id=${encodeURIComponent(video.creator_id)}" class="creator-meta" style="text-decoration:none;">
            <img class="creator-avatar" src="${sg.escapeHtml(avatar)}" alt="${sg.escapeHtml(video.creator_name)}">
            <div>
              <div class="creator-name">${sg.escapeHtml(video.creator_name)}</div>
              <div class="creator-sub">${sg.escapeHtml(video.creator_college || "Student Creator")} • ${sg.formatDate(video.created_at)}</div>
            </div>
          </a>
          <div style="display:flex;align-items:center;gap:8px;">
            <span class="badge badge-purple">${sg.escapeHtml(video.subject_category)}</span>
            ${
              user && user.id !== video.creator_id
                ? `<button type="button" class="btn btn-sm ${video.is_following_creator ? "btn-primary" : "btn-outline"} follow-btn" data-creator-id="${video.creator_id}">
                    ${video.is_following_creator ? "Following" : "Follow"}
                  </button>`
                : ""
            }
          </div>
        </div>

        <div class="video-player-shell">
          <video class="feed-video-el" data-video-id="${video.id}" src="${sg.escapeHtml(streamUrl)}" controls preload="metadata" playsinline></video>
        </div>

        <div class="video-action-bar">
          <div class="video-action-group">
            <button type="button" class="action-btn like-btn ${video.is_liked ? "active" : ""}" data-video-id="${video.id}">
              <span>${video.is_liked ? "Liked" : "Like"}</span>
              <span class="like-count">${video.like_count ?? 0}</span>
            </button>
            <a href="/video.html?id=${encodeURIComponent(video.id)}" class="action-btn">
              Comments (${video.comment_count ?? 0})
            </a>
            <button type="button" class="action-btn save-btn ${video.is_saved ? "active" : ""}" data-video-id="${video.id}">
              ${video.is_saved ? "Saved" : "Save"}
            </button>
          </div>
          <button type="button" class="action-btn share-btn" data-video-id="${video.id}" data-title="${sg.escapeHtml(video.title)}">
            Share
          </button>
        </div>

        <div class="video-post-body">
          <h2 class="video-post-title">
            <a href="/video.html?id=${encodeURIComponent(video.id)}" style="color:inherit;">
              ${sg.escapeHtml(video.title)}
            </a>
          </h2>
          <p class="video-post-desc">${sg.escapeHtml(video.description)}</p>
          ${sg.renderHashtags(video.hashtags)}
        </div>
      </article>
    `;
  }

  function attachVideoWatchTracking() {
    feedStream.querySelectorAll(".feed-video-el").forEach((videoEl) => {
      let startedAt = null;
      let totalWatched = 0;

      const flushWatch = () => {
        if (startedAt) {
          totalWatched += (Date.now() - startedAt) / 1000;
          startedAt = null;
        }
        if (user && totalWatched >= 2) {
          const seconds = Math.round(totalWatched);
          totalWatched = 0;
          sg.apiFetch(`/api/videos/${videoEl.dataset.videoId}/watch`, {
            method: "POST",
            body: JSON.stringify({ watch_duration_seconds: seconds }),
          }).catch(() => {});
        }
      };

      videoEl.addEventListener("play", () => {
        startedAt = Date.now();
      });
      videoEl.addEventListener("pause", flushWatch);
      videoEl.addEventListener("ended", flushWatch);
    });
  }

  function attachActionHandlers() {
    feedStream.querySelectorAll(".like-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (!user) {
          sg.showToast("Please log in to like videos.", "warning");
          return;
        }
        try {
          const res = await sg.apiFetch(`/api/videos/${btn.dataset.videoId}/like`, { method: "POST" });
          btn.classList.toggle("active", res.liked);
          btn.querySelector("span:first-child").textContent = res.liked ? "Liked" : "Like";
          btn.querySelector(".like-count").textContent = res.like_count;
        } catch (err) {
          sg.showToast(err.message, "error");
        }
      });
    });

    feedStream.querySelectorAll(".save-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (!user) {
          sg.showToast("Please log in to save videos.", "warning");
          return;
        }
        try {
          const res = await sg.apiFetch(`/api/videos/${btn.dataset.videoId}/save`, { method: "POST" });
          btn.classList.toggle("active", res.saved);
          btn.textContent = res.saved ? "Saved" : "Save";
          sg.showToast(res.saved ? "Saved to your library." : "Removed from saved.", "success");
        } catch (err) {
          sg.showToast(err.message, "error");
        }
      });
    });

    feedStream.querySelectorAll(".follow-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          const res = await sg.apiFetch(`/api/users/${btn.dataset.creatorId}/follow`, { method: "POST" });
          btn.textContent = res.following ? "Following" : "Follow";
          btn.classList.toggle("btn-primary", res.following);
          btn.classList.toggle("btn-outline", !res.following);
        } catch (err) {
          sg.showToast(err.message, "error");
        }
      });
    });

    feedStream.querySelectorAll(".share-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        sg.shareVideo(btn.dataset.videoId, btn.dataset.title);
      });
    });
  }

  async function loadFeed(mode) {
    feedStream.innerHTML = `
      <div class="loading-box">
        <div class="spinner"></div>
        <span>Loading educational videos...</span>
      </div>
    `;

    try {
      const endpoint =
        mode === "recommended"
          ? "/api/recommendations"
          : `/api/videos?mode=${encodeURIComponent(mode)}`;
      const data = await sg.apiFetch(endpoint);
      const videos = data.videos || [];

      if (!videos.length) {
        feedStream.innerHTML = `
          <div class="empty-state">
            <h3>No Approved Study Videos Yet</h3>
            <p>${
              mode === "following"
                ? "Follow student creators or explore topics to see their videos here."
                : "Be the first to share a short academic explainer with your community!"
            }</p>
            <a href="/upload.html" class="btn btn-primary">Upload a Study Video</a>
          </div>
        `;
        return;
      }

      feedStream.innerHTML = videos.map(renderPostCard).join("");
      attachVideoWatchTracking();
      attachActionHandlers();
    } catch (err) {
      feedStream.innerHTML = `
        <div class="empty-state">
          <h3>Unable to Load Study Feed</h3>
          <p>${sg.escapeHtml(err.message)}</p>
        </div>
      `;
    }
  }

  document.querySelectorAll("[data-feed-mode]").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll("[data-feed-mode]").forEach((b) => b.classList.remove("active"));
      tab.classList.add("active");
      activeMode = tab.dataset.feedMode;
      loadFeed(activeMode);
    });
  });

  loadSidebarTopics();
  loadFeed(activeMode);
});
