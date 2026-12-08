/**
 * Notifications Page Handler
 */

document.addEventListener("studygram:ready", async (event) => {
  const sg = window.StudyGram;
  const user = event.detail.user;
  const listEl = document.getElementById("notifications-list");
  const markAllBtn = document.getElementById("mark-all-read-btn");

  if (!user) {
    listEl.innerHTML = `
      <div class="empty-state">
        <h3>Sign In to View Notifications</h3>
        <p>See AI moderation decisions, replies, and follower updates once signed in.</p>
        <a href="/login.html" class="btn btn-primary">Student Login</a>
      </div>
    `;
    markAllBtn.classList.add("hidden");
    return;
  }

  async function loadNotifications() {
    try {
      const data = await sg.apiFetch("/api/notifications");
      const items = data.notifications || [];

      if (!items.length) {
        listEl.innerHTML = `
          <div class="empty-state" style="border:none;">
            <h3>You're All Caught Up</h3>
            <p>New moderation updates and social interactions will appear here.</p>
          </div>
        `;
        return;
      }

      listEl.innerHTML = items
        .map(
          (n) => `
          <div class="comment-item" style="background:${n.is_read ? "#fff" : "var(--purple-50)"};padding:14px;border-radius:10px;margin-bottom:8px;">
            <div>
              <div style="font-weight:${n.is_read ? "500" : "700"};">${sg.escapeHtml(n.message)}</div>
              <div class="creator-sub">${sg.formatDate(n.created_at)}</div>
            </div>
            <div style="display:flex;gap:8px;align-items:center;">
              ${
                n.related_video_id
                  ? `<a href="/video.html?id=${encodeURIComponent(n.related_video_id)}" class="btn btn-secondary btn-sm">View</a>`
                  : ""
              }
              ${
                !n.is_read
                  ? `<button type="button" class="btn btn-outline btn-sm mark-read-btn" data-notif-id="${n.id}">Mark Read</button>`
                  : ""
              }
            </div>
          </div>
        `
        )
        .join("");

      listEl.querySelectorAll(".mark-read-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
          try {
            await sg.apiFetch(`/api/notifications/${btn.dataset.notifId}/read`, {
              method: "POST",
            });
            loadNotifications();
          } catch (err) {
            sg.showToast(err.message, "error");
          }
        });
      });
    } catch (err) {
      listEl.innerHTML = `<div class="alert alert-error">${sg.escapeHtml(err.message)}</div>`;
    }
  }

  markAllBtn.addEventListener("click", async () => {
    try {
      await sg.apiFetch("/api/notifications/read-all", { method: "POST" });
      sg.showToast("All notifications marked as read.", "success");
      loadNotifications();
    } catch (err) {
      sg.showToast(err.message, "error");
    }
  });

  loadNotifications();
});
