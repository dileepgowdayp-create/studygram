/**
 * StudyGram Shared Frontend Utilities
 * Handles API requests (with CSRF protection), session state,
 * responsive navigation, toast notifications, and reusable video tiles.
 */

window.StudyGram = (() => {
  let currentUser = null;
  let csrfToken = null;

  function escapeHtml(value) {
    if (value === null || value === undefined) return "";
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function showToast(message, type = "info") {
    const container = document.getElementById("toast-container");
    if (!container) return;
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => {
      toast.remove();
    }, 3600);
  }

  function formatDate(isoStr) {
    if (!isoStr) return "";
    const date = new Date(isoStr);
    if (Number.isNaN(date.getTime())) return isoStr;
    return date.toLocaleDateString(undefined, {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  }

  function renderHashtags(hashtagsStr) {
    if (!hashtagsStr) return "";
    const tags = String(hashtagsStr)
      .split(/[\s,]+/)
      .map((t) => t.trim())
      .filter(Boolean);
    if (!tags.length) return "";
    return `<div class="hashtag-row">${tags
      .map((tag) => {
        const formatted = tag.startsWith("#") ? tag : `#${tag}`;
        return `<a href="/explore.html?q=${encodeURIComponent(formatted)}" class="hashtag-pill">${escapeHtml(formatted)}</a>`;
      })
      .join("")}</div>`;
  }

  function statusBadge(status) {
    const map = {
      APPROVED: ["badge-approved", "Approved"],
      PENDING_REVIEW: ["badge-pending", "Pending Review"],
      REJECTED: ["badge-rejected", "Rejected"],
    };
    const [cls, label] = map[status] || ["badge-purple", status || "Unknown"];
    return `<span class="badge ${cls}">${escapeHtml(label)}</span>`;
  }

  async function ensureCsrfToken() {
    if (csrfToken) return csrfToken;
    try {
      const res = await fetch("/api/auth/csrf-token", { credentials: "same-origin" });
      if (res.ok) {
        const data = await res.json();
        csrfToken = data.csrf_token || null;
      }
    } catch (_err) {
      // Backend auth routes may not be wired yet during Phase 2
    }
    return csrfToken;
  }

  async function apiFetch(url, options = {}) {
    const method = (options.method || "GET").toUpperCase();
    const headers = new Headers(options.headers || {});
    const isFormData = options.body instanceof FormData;

    if (!isFormData && options.body && !headers.has("Content-Type")) {
      headers.set("Content-Type", "application/json");
    }

    if (method !== "GET" && method !== "HEAD") {
      const token = await ensureCsrfToken();
      if (token) {
        headers.set("X-CSRFToken", token);
      }
    }

    const response = await fetch(url, {
      ...options,
      method,
      headers,
      credentials: "same-origin",
    });

    let payload = null;
    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
      payload = await response.json();
    } else {
      const text = await response.text();
      payload = { message: text };
    }

    if (!response.ok) {
      const errMsg =
        (payload && (payload.error || payload.message)) ||
        `Request failed (${response.status})`;
      const error = new Error(errMsg);
      error.status = response.status;
      error.payload = payload;
      throw error;
    }

    return payload;
  }

  function renderNavbar(user, unreadCount = 0) {
    const header = document.getElementById("navbar");
    if (!header) return;

    const currentPath = window.location.pathname;
    const active = (path) => (currentPath === path ? "active" : "");

    const authLinks = user
      ? `
        <li><a href="/feed.html" class="${active("/feed.html")}">Home</a></li>
        <li><a href="/explore.html" class="${active("/explore.html")}">Explore</a></li>
        <li><a href="/communities.html" class="${active("/communities.html")}">Communities</a></li>
        <li><a href="/upload.html" class="${active("/upload.html")}">Upload</a></li>
        <li><a href="/saved.html" class="${active("/saved.html")}">Saved Posts</a></li>
        <li>
          <a href="/notifications.html" class="${active("/notifications.html")}">
            Alerts ${unreadCount > 0 ? `<span class="nav-badge">${unreadCount}</span>` : ""}
          </a>
        </li>
        <li><a href="/profile.html" class="${active("/profile.html")}">Profile</a></li>
        <li><button type="button" id="logout-btn" class="nav-link-btn">Logout</button></li>
      `
      : `
        <li><a href="/index.html" class="${active("/index.html") || active("/") ? "active" : ""}">Home</a></li>
        <li><a href="/explore.html" class="${active("/explore.html")}">Explore</a></li>
        <li><a href="/communities.html" class="${active("/communities.html")}">Communities</a></li>
        <li><a href="/login.html" class="${active("/login.html")}">Login</a></li>
        <li><a href="/register.html" class="btn btn-primary btn-sm">Sign Up</a></li>
      `;

    header.innerHTML = `
      <div class="container navbar-inner">
        <a href="${user ? "/feed.html" : "/index.html"}" class="brand-logo">
          <img src="/assets/logo.svg" alt="StudyGram logo">
          <span>StudyGram</span>
        </a>
        <button type="button" class="nav-toggle" id="nav-toggle-btn" aria-label="Toggle menu">Menu</button>
        <ul class="nav-links" id="nav-links-list">
          ${authLinks}
        </ul>
      </div>
    `;

    const toggleBtn = document.getElementById("nav-toggle-btn");
    const linksList = document.getElementById("nav-links-list");
    if (toggleBtn && linksList) {
      toggleBtn.addEventListener("click", () => {
        linksList.classList.toggle("open");
      });
    }

    const logoutBtn = document.getElementById("logout-btn");
    if (logoutBtn) {
      logoutBtn.addEventListener("click", async () => {
        try {
          await apiFetch("/api/auth/logout", { method: "POST" });
          showToast("Logged out successfully.", "success");
          window.location.href = "/login.html";
        } catch (err) {
          showToast(err.message, "error");
        }
      });
    }
  }

  async function shareVideo(videoId, title) {
    const shareUrl = `${window.location.origin}/video.html?id=${encodeURIComponent(videoId)}`;
    if (navigator.share) {
      try {
        await navigator.share({
          title: title || "StudyGram Educational Video",
          text: "Check out this educational video on StudyGram:",
          url: shareUrl,
        });
        return;
      } catch (err) {
        if (err && err.name === "AbortError") return;
      }
    }

    try {
      await navigator.clipboard.writeText(shareUrl);
      showToast("Video link copied to clipboard!", "success");
    } catch (_err) {
      window.prompt("Copy this video link:", shareUrl);
    }
  }

  function renderVideoTile(video, extraFooterHtml = "") {
    const streamUrl = video.video_url || `/api/videos/${video.id}/stream`;
    return `
      <article class="video-tile card-hover">
        <a href="/video.html?id=${encodeURIComponent(video.id)}" class="video-tile-media">
          <video src="${escapeHtml(streamUrl)}" preload="metadata" muted playsinline></video>
        </a>
        <div class="video-tile-body">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <span class="badge badge-purple">${escapeHtml(video.subject_category || "Academic")}</span>
            ${video.show_status ? statusBadge(video.status) : ""}
          </div>
          <a href="/video.html?id=${encodeURIComponent(video.id)}" style="color:inherit;font-weight:700;font-size:1rem;">
            ${escapeHtml(video.title)}
          </a>
          <p class="page-subtitle" style="margin:0;font-size:0.86rem;">
            ${escapeHtml((video.description || "").slice(0, 95))}${(video.description || "").length > 95 ? "..." : ""}
          </p>
          <div class="video-tile-meta">
            <span>By ${escapeHtml(video.creator_name || "Student")}</span>
            <span>${video.like_count ?? 0} likes • ${video.comment_count ?? 0} comments</span>
          </div>
          ${extraFooterHtml}
        </div>
      </article>
    `;
  }

  async function init() {
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/sw.js").catch(() => {});
    }
    let unread = 0;
    try {
      const data = await apiFetch("/api/auth/me");
      currentUser = data.user || null;
      unread = data.unread_notifications || 0;
      if (data.csrf_token) csrfToken = data.csrf_token;
    } catch (_err) {
      currentUser = null;
    }
    renderNavbar(currentUser, unread);
    document.dispatchEvent(new CustomEvent("studygram:ready", { detail: { user: currentUser } }));
    return currentUser;
  }

  document.addEventListener("DOMContentLoaded", init);

  return {
    getUser: () => currentUser,
    apiFetch,
    ensureCsrfToken,
    showToast,
    escapeHtml,
    formatDate,
    renderHashtags,
    statusBadge,
    renderVideoTile,
    shareVideo,
  };
})();
