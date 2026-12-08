/**
 * Saved Videos Page Handler
 */

document.addEventListener("studygram:ready", async (event) => {
  const sg = window.StudyGram;
  const user = event.detail.user;
  const grid = document.getElementById("saved-videos-grid");

  if (!user) {
    grid.innerHTML = `
      <div class="empty-state" style="grid-column:1 / -1;">
        <h3>Sign In to View Saved Videos</h3>
        <p>Log in to bookmark study reels and revisit them before exams.</p>
        <a href="/login.html" class="btn btn-primary">Student Login</a>
      </div>
    `;
    return;
  }

  async function loadSaved() {
    try {
      const data = await sg.apiFetch("/api/users/me/saved");
      const videos = data.videos || [];

      if (!videos.length) {
        grid.innerHTML = `
          <div class="empty-state" style="grid-column:1 / -1;">
            <h3>No Saved Videos Yet</h3>
            <p>Tap Save on any video in the Study Feed to keep it here for quick revision.</p>
            <a href="/feed.html" class="btn btn-primary">Browse Study Feed</a>
          </div>
        `;
        return;
      }

      grid.innerHTML = videos
        .map((v) =>
          sg.renderVideoTile(
            v,
            `<button type="button" class="btn btn-outline btn-sm unsave-btn" data-video-id="${v.id}">Remove from Saved</button>`
          )
        )
        .join("");

      grid.querySelectorAll(".unsave-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
          try {
            await sg.apiFetch(`/api/videos/${btn.dataset.videoId}/save`, { method: "POST" });
            sg.showToast("Removed from saved videos.", "success");
            loadSaved();
          } catch (err) {
            sg.showToast(err.message, "error");
          }
        });
      });
    } catch (err) {
      grid.innerHTML = `
        <div class="empty-state" style="grid-column:1 / -1;">
          <h3>Unable to Load Saved Videos</h3>
          <p>${sg.escapeHtml(err.message)}</p>
        </div>
      `;
    }
  }

  loadSaved();
});
