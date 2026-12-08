/**
 * StudyGram Administrator Portal & Moderation Dashboard Handler
 */

document.addEventListener("DOMContentLoaded", () => {
  const sg = window.StudyGram;

  // ---------- Admin Login Page ----------
  const adminLoginForm = document.getElementById("admin-login-form");
  if (adminLoginForm) {
    const alertBox = document.getElementById("admin-login-alert");

    adminLoginForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      alertBox.classList.add("hidden");

      const email = document.getElementById("admin_email").value.trim();
      const password = document.getElementById("admin_password").value;

      if (!email || !password) {
        alertBox.textContent = "Please enter administrator email and password.";
        alertBox.classList.remove("hidden");
        return;
      }

      const btn = document.getElementById("admin-login-btn");
      btn.disabled = true;
      btn.textContent = "Verifying...";

      try {
        await sg.apiFetch("/api/admin/auth/login", {
          method: "POST",
          body: JSON.stringify({ email, password }),
        });
        sg.showToast("Administrator session active.", "success");
        window.location.href = "/admin.html";
      } catch (err) {
        alertBox.textContent = err.message;
        alertBox.classList.remove("hidden");
      } finally {
        btn.disabled = false;
        btn.textContent = "Sign In to Admin Dashboard";
      }
    });
    return;
  }

  // ---------- Admin Dashboard Page ----------
  const statsGrid = document.getElementById("admin-stats-grid");
  if (!statsGrid) return;

  const panels = {
    pending: document.getElementById("panel-pending"),
    "all-videos": document.getElementById("panel-all-videos"),
    reports: document.getElementById("panel-reports"),
    users: document.getElementById("panel-users"),
    communities: document.getElementById("panel-communities"),
  };

  async function loadDashboardStats() {
    try {
      const data = await sg.apiFetch("/api/admin/dashboard");
      const stats = data.stats || {};
      document.getElementById("stat-users").textContent = stats.total_users ?? 0;
      document.getElementById("stat-videos").textContent = stats.total_videos ?? 0;
      document.getElementById("stat-approved").textContent = stats.approved_videos ?? 0;
      document.getElementById("stat-pending").textContent = stats.pending_videos ?? 0;
      document.getElementById("stat-rejected").textContent = stats.rejected_videos ?? 0;
      document.getElementById("stat-communities").textContent = stats.total_communities ?? 0;
    } catch (err) {
      if (err.status === 401 || err.status === 403) {
        window.location.href = "/admin-login.html";
        return;
      }
      sg.showToast(err.message, "error");
    }
  }

  function renderModerationCard(video) {
    const pct = Math.round((video.ai_confidence_score || 0) * 100);
    const streamUrl = video.video_url || `/api/videos/${video.id}/stream`;

    return `
      <article class="moderation-card">
        <div class="moderation-video-box">
          <video src="${sg.escapeHtml(streamUrl)}" controls preload="metadata"></video>
        </div>
        <div>
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:8px;">
            <span class="badge badge-purple">${sg.escapeHtml(video.subject_category)}</span>
            ${sg.statusBadge(video.status)}
          </div>
          <h3 style="margin:0 0 6px;">${sg.escapeHtml(video.title)}</h3>
          <p class="page-subtitle" style="margin:0 0 8px;">${sg.escapeHtml(video.description)}</p>
          <p class="creator-sub" style="margin:0 0 10px;">
            Uploaded by <strong>${sg.escapeHtml(video.creator_name)}</strong> • Hashtags: ${sg.escapeHtml(video.hashtags)}
          </p>
          <div style="margin-bottom:14px;">
            <div style="display:flex;justify-content:space-between;font-size:0.84rem;font-weight:600;">
              <span>AI Prediction: ${sg.escapeHtml(video.ai_prediction || "N/A")}</span>
              <span>Confidence: ${pct}%</span>
            </div>
            <div class="confidence-bar">
              <div class="confidence-bar-fill" style="width:${pct}%;"></div>
            </div>
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;">
            <input type="text" class="form-control mod-note-input" data-video-id="${video.id}" placeholder="Optional moderation note..." style="max-width:280px;">
            <button type="button" class="btn btn-success btn-sm approve-video-btn" data-video-id="${video.id}">Approve</button>
            <button type="button" class="btn btn-danger btn-sm reject-video-btn" data-video-id="${video.id}">Reject</button>
          </div>
        </div>
      </article>
    `;
  }

  async function loadPendingQueue() {
    const panel = panels.pending;
    panel.innerHTML = `<div class="loading-box"><div class="spinner"></div><span>Loading pending review queue...</span></div>`;
    try {
      const data = await sg.apiFetch("/api/admin/pending-videos");
      const videos = data.videos || [];
      if (!videos.length) {
        panel.innerHTML = `<div class="empty-state"><h3>Queue Clear</h3><p>No pending videos require manual review right now.</p></div>`;
        return;
      }
      panel.innerHTML = videos.map(renderModerationCard).join("");
      attachModerationButtons(panel);
    } catch (err) {
      panel.innerHTML = `<div class="alert alert-error">${sg.escapeHtml(err.message)}</div>`;
    }
  }

  async function loadAllVideos() {
    const panel = panels["all-videos"];
    panel.innerHTML = `<div class="loading-box"><div class="spinner"></div><span>Loading all uploaded videos...</span></div>`;
    try {
      const data = await sg.apiFetch("/api/admin/videos");
      const videos = data.videos || [];
      panel.innerHTML = videos.length
        ? videos.map(renderModerationCard).join("")
        : `<div class="empty-state"><h3>No Uploaded Videos</h3></div>`;
      attachModerationButtons(panel);
    } catch (err) {
      panel.innerHTML = `<div class="alert alert-error">${sg.escapeHtml(err.message)}</div>`;
    }
  }

  function attachModerationButtons(scope) {
    scope.querySelectorAll(".approve-video-btn, .reject-video-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const videoId = btn.dataset.videoId;
        const action = btn.classList.contains("approve-video-btn") ? "approve" : "reject";
        const noteInput = scope.querySelector(`.mod-note-input[data-video-id="${videoId}"]`);
        const note = noteInput ? noteInput.value.trim() : "";
        try {
          await sg.apiFetch(`/api/admin/videos/${videoId}/${action}`, {
            method: "POST",
            body: JSON.stringify({ note }),
          });
          sg.showToast(`Video ${action}d.`, "success");
          loadDashboardStats();
          loadPendingQueue();
          if (!panels["all-videos"].classList.contains("hidden")) loadAllVideos();
        } catch (err) {
          sg.showToast(err.message, "error");
        }
      });
    });
  }

  async function loadReports() {
    const panel = panels.reports;
    try {
      const data = await sg.apiFetch("/api/admin/reports");
      const reports = data.reports || [];
      if (!reports.length) {
        panel.innerHTML = `<div class="empty-state"><h3>No Reports</h3><p>No reported videos pending review.</p></div>`;
        return;
      }
      panel.innerHTML = `
        <div class="data-table-wrap">
          <table class="data-table">
            <thead>
              <tr><th>Video</th><th>Reporter</th><th>Reason</th><th>Status</th><th>Action</th></tr>
            </thead>
            <tbody>
              ${reports
                .map(
                  (r) => `
                  <tr>
                    <td><a href="/video.html?id=${encodeURIComponent(r.video_id)}">${sg.escapeHtml(r.video_title)}</a></td>
                    <td>${sg.escapeHtml(r.reporter_name)}</td>
                    <td>${sg.escapeHtml(r.reason)}</td>
                    <td>${sg.escapeHtml(r.status)}</td>
                    <td>
                      <button type="button" class="btn btn-danger btn-sm resolve-report-btn" data-report-id="${r.id}" data-action="reject_video">Reject Video</button>
                      <button type="button" class="btn btn-outline btn-sm resolve-report-btn" data-report-id="${r.id}" data-action="dismiss">Dismiss</button>
                    </td>
                  </tr>
                `
                )
                .join("")}
            </tbody>
          </table>
        </div>
      `;
      panel.querySelectorAll(".resolve-report-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
          try {
            await sg.apiFetch(`/api/admin/reports/${btn.dataset.reportId}/resolve`, {
              method: "POST",
              body: JSON.stringify({ action: btn.dataset.action }),
            });
            sg.showToast("Report updated.", "success");
            loadReports();
            loadDashboardStats();
          } catch (err) {
            sg.showToast(err.message, "error");
          }
        });
      });
    } catch (err) {
      panel.innerHTML = `<div class="alert alert-error">${sg.escapeHtml(err.message)}</div>`;
    }
  }

  async function loadUsers() {
    const panel = panels.users;
    try {
      const data = await sg.apiFetch("/api/admin/users");
      const users = data.users || [];
      panel.innerHTML = `
        <div class="data-table-wrap">
          <table class="data-table">
            <thead>
              <tr><th>Name</th><th>Email</th><th>College</th><th>Branch</th><th>Status</th><th>Action</th></tr>
            </thead>
            <tbody>
              ${users
                .map(
                  (u) => `
                  <tr>
                    <td><a href="/profile.html?user_id=${encodeURIComponent(u.id)}">${sg.escapeHtml(u.full_name)}</a></td>
                    <td>${sg.escapeHtml(u.email)}</td>
                    <td>${sg.escapeHtml(u.college)}</td>
                    <td>${sg.escapeHtml(u.domain_name || "-")}</td>
                    <td><span class="badge ${u.is_active ? "badge-approved" : "badge-rejected"}">${u.is_active ? "Active" : "Disabled"}</span></td>
                    <td>
                      <button type="button" class="btn btn-sm ${u.is_active ? "btn-danger" : "btn-success"} toggle-user-btn" data-user-id="${u.id}">
                        ${u.is_active ? "Disable" : "Reactivate"}
                      </button>
                    </td>
                  </tr>
                `
                )
                .join("")}
            </tbody>
          </table>
        </div>
      `;
      panel.querySelectorAll(".toggle-user-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
          try {
            await sg.apiFetch(`/api/admin/users/${btn.dataset.userId}/toggle-status`, {
              method: "POST",
            });
            sg.showToast("Student account status updated.", "success");
            loadUsers();
          } catch (err) {
            sg.showToast(err.message, "error");
          }
        });
      });
    } catch (err) {
      panel.innerHTML = `<div class="alert alert-error">${sg.escapeHtml(err.message)}</div>`;
    }
  }

  async function loadCommunitiesManager() {
    const panel = panels.communities;
    try {
      const [commData, catalogData] = await Promise.all([
        sg.apiFetch("/api/communities"),
        sg.apiFetch("/api/communities/catalog"),
      ]);
      const communities = commData.communities || [];
      const domains = catalogData.domains || [];

      panel.innerHTML = `
        <div class="grid-2" style="margin-bottom:20px;">
          <form id="create-community-form" class="card">
            <h3 style="margin-top:0;">Create Subject Community</h3>
            <div class="form-group">
              <label class="form-label" for="new_comm_name">Community Name</label>
              <input class="form-control" id="new_comm_name" required placeholder="e.g., Cloud Computing">
            </div>
            <div class="form-group">
              <label class="form-label" for="new_comm_domain">Academic Branch</label>
              <select class="form-select" id="new_comm_domain" required>
                ${domains.map((d) => `<option value="${d.id}">${sg.escapeHtml(d.name)}</option>`).join("")}
              </select>
            </div>
            <div class="form-group">
              <label class="form-label" for="new_comm_desc">Description</label>
              <input class="form-control" id="new_comm_desc" required placeholder="Short summary of learning topics">
            </div>
            <button type="submit" class="btn btn-primary btn-sm">Create Community</button>
          </form>

          <form id="create-topic-form" class="card">
            <h3 style="margin-top:0;">Add Subject Topic / Category</h3>
            <div class="form-group">
              <label class="form-label" for="new_topic_name">Topic Name</label>
              <input class="form-control" id="new_topic_name" required placeholder="e.g., Compiler Design">
            </div>
            <div class="form-group">
              <label class="form-label" for="new_topic_domain">Academic Branch</label>
              <select class="form-select" id="new_topic_domain" required>
                ${domains.map((d) => `<option value="${d.id}">${sg.escapeHtml(d.name)}</option>`).join("")}
              </select>
            </div>
            <button type="submit" class="btn btn-secondary btn-sm">Add Topic</button>
          </form>
        </div>

        <div class="data-table-wrap">
          <table class="data-table">
            <thead><tr><th>Community</th><th>Branch</th><th>Members</th><th>Type</th></tr></thead>
            <tbody>
              ${communities
                .map(
                  (c) => `<tr>
                    <td>${sg.escapeHtml(c.name)}</td>
                    <td>${sg.escapeHtml(c.domain_name || "-")}</td>
                    <td>${c.member_count ?? 0}</td>
                    <td>${c.is_branch_default ? "Branch Default" : "Topic Community"}</td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      `;

      document.getElementById("create-community-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
          await sg.apiFetch("/api/admin/communities", {
            method: "POST",
            body: JSON.stringify({
              name: document.getElementById("new_comm_name").value.trim(),
              domain_id: Number(document.getElementById("new_comm_domain").value),
              description: document.getElementById("new_comm_desc").value.trim(),
            }),
          });
          sg.showToast("Community created!", "success");
          loadDashboardStats();
          loadCommunitiesManager();
        } catch (err) {
          sg.showToast(err.message, "error");
        }
      });

      document.getElementById("create-topic-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
          await sg.apiFetch("/api/admin/topics", {
            method: "POST",
            body: JSON.stringify({
              name: document.getElementById("new_topic_name").value.trim(),
              domain_id: Number(document.getElementById("new_topic_domain").value),
            }),
          });
          sg.showToast("Topic category added!", "success");
        } catch (err) {
          sg.showToast(err.message, "error");
        }
      });
    } catch (err) {
      panel.innerHTML = `<div class="alert alert-error">${sg.escapeHtml(err.message)}</div>`;
    }
  }

  document.querySelectorAll("[data-admin-tab]").forEach((tabBtn) => {
    tabBtn.addEventListener("click", () => {
      document.querySelectorAll("[data-admin-tab]").forEach((b) => b.classList.remove("active"));
      tabBtn.classList.add("active");
      const key = tabBtn.dataset.adminTab;
      Object.entries(panels).forEach(([k, el]) => el.classList.toggle("hidden", k !== key));

      if (key === "pending") loadPendingQueue();
      if (key === "all-videos") loadAllVideos();
      if (key === "reports") loadReports();
      if (key === "users") loadUsers();
      if (key === "communities") loadCommunitiesManager();
    });
  });

  document.getElementById("admin-logout-btn").addEventListener("click", async () => {
    try {
      await sg.apiFetch("/api/admin/auth/logout", { method: "POST" });
      window.location.href = "/admin-login.html";
    } catch (err) {
      sg.showToast(err.message, "error");
    }
  });

  loadDashboardStats();
  loadPendingQueue();
});
