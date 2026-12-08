/**
 * Student Profile Page Handler
 */

document.addEventListener("studygram:ready", async (event) => {
  const sg = window.StudyGram;
  const currentUser = event.detail.user;
  const headerEl = document.getElementById("profile-header");
  const editPanel = document.getElementById("edit-profile-panel");
  const editForm = document.getElementById("edit-profile-form");
  const videosGrid = document.getElementById("profile-videos-grid");
  const videosHeading = document.getElementById("profile-videos-heading");

  const params = new URLSearchParams(window.location.search);
  const requestedUserId = params.get("user_id");

  if (!requestedUserId && !currentUser) {
    headerEl.innerHTML = `
      <div class="empty-state">
        <h3>Sign In to View Your Profile</h3>
        <p>Log in to manage your learning interests and track your uploaded study videos.</p>
        <a href="/login.html" class="btn btn-primary">Student Login</a>
      </div>
    `;
    return;
  }

  const endpoint = requestedUserId
    ? `/api/users/${encodeURIComponent(requestedUserId)}`
    : "/api/users/me";

  let selectedTopicIds = new Set();

  async function loadProfile() {
    try {
      const data = await sg.apiFetch(endpoint);
      const profile = data.user;
      const videos = data.videos || [];
      const isOwner = Boolean(currentUser && currentUser.id === profile.id);

      selectedTopicIds = new Set((profile.interests || []).map((t) => String(t.id)));

      headerEl.innerHTML = `
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:20px;">
          <div style="display:flex;align-items:center;gap:18px;flex-wrap:wrap;">
            <img src="${sg.escapeHtml(profile.avatar_url || "/assets/default-avatar.svg")}" alt="${sg.escapeHtml(profile.full_name)}" style="width:84px;height:84px;border-radius:50%;object-fit:cover;border:3px solid var(--purple-200);">
            <div>
              <h1 style="margin:0 0 4px;font-size:1.55rem;">${sg.escapeHtml(profile.full_name)}</h1>
              <p class="page-subtitle" style="margin:0 0 6px;">
                ${sg.escapeHtml(profile.college)} • ${sg.escapeHtml(profile.domain_name || "")} • ${sg.escapeHtml(profile.year_of_study)}
              </p>
              ${profile.bio ? `<p style="margin:0 0 8px;color:var(--text-secondary);">${sg.escapeHtml(profile.bio)}</p>` : ""}
              <div style="display:flex;gap:16px;font-size:0.9rem;font-weight:700;color:var(--purple-700);">
                <span>${profile.followers_count ?? 0} Followers</span>
                <span>${profile.following_count ?? 0} Following</span>
                <span>${videos.length} Videos</span>
              </div>
            </div>
          </div>

          <div style="display:flex;gap:10px;flex-wrap:wrap;">
            ${
              isOwner
                ? `<button type="button" id="open-edit-profile" class="btn btn-secondary">Edit Profile &amp; Interests</button>
                   <a href="/upload.html" class="btn btn-primary">+ Upload Video</a>`
                : currentUser
                  ? `<button type="button" id="profile-follow-btn" class="btn ${profile.is_following ? "btn-primary" : "btn-outline"}">
                      ${profile.is_following ? "Following" : "Follow"}
                    </button>`
                  : ""
            }
          </div>
        </div>
        ${
          (profile.interests || []).length
            ? `<div class="hashtag-row" style="margin-top:16px;">${profile.interests
                .map((i) => `<span class="badge badge-purple">${sg.escapeHtml(i.name)}</span>`)
                .join("")}</div>`
            : ""
        }
      `;

      videosHeading.textContent = isOwner
        ? "My Uploaded Videos (Including Review Status)"
        : `Videos by ${profile.full_name}`;

      if (!videos.length) {
        videosGrid.innerHTML = `
          <div class="empty-state" style="grid-column:1 / -1;">
            <h3>No Videos Uploaded Yet</h3>
            <p>${isOwner ? "Share your first 60-second academic explainer!" : "This creator hasn't published approved videos yet."}</p>
          </div>
        `;
      } else {
        videosGrid.innerHTML = videos
          .map((v) => {
            v.show_status = isOwner;
            const extra = isOwner
              ? `<button type="button" class="btn btn-outline btn-sm delete-video-btn" data-video-id="${v.id}">Delete Video</button>`
              : "";
            return sg.renderVideoTile(v, extra);
          })
          .join("");

        videosGrid.querySelectorAll(".delete-video-btn").forEach((btn) => {
          btn.addEventListener("click", async () => {
            if (!window.confirm("Delete this uploaded video permanently?")) return;
            try {
              await sg.apiFetch(`/api/videos/${btn.dataset.videoId}`, { method: "DELETE" });
              sg.showToast("Video deleted.", "success");
              loadProfile();
            } catch (err) {
              sg.showToast(err.message, "error");
            }
          });
        });
      }

      const openEditBtn = document.getElementById("open-edit-profile");
      if (openEditBtn) {
        openEditBtn.addEventListener("click", async () => {
          document.getElementById("edit_full_name").value = profile.full_name || "";
          document.getElementById("edit_college").value = profile.college || "";
          document.getElementById("edit_year").value = profile.year_of_study || "1st Year";
          document.getElementById("edit_bio").value = profile.bio || "";

          const chipBox = document.getElementById("edit-interest-chips");
          try {
            const topicData = await sg.apiFetch("/api/topics");
            chipBox.innerHTML = (topicData.topics || [])
              .map((t) => {
                const isSel = selectedTopicIds.has(String(t.id));
                return `<button type="button" class="chip ${isSel ? "selected" : ""}" data-topic-id="${t.id}">${sg.escapeHtml(t.name)}</button>`;
              })
              .join("");

            chipBox.querySelectorAll(".chip").forEach((chip) => {
              chip.addEventListener("click", () => {
                const tid = chip.dataset.topicId;
                if (selectedTopicIds.has(tid)) {
                  selectedTopicIds.delete(tid);
                  chip.classList.remove("selected");
                } else {
                  selectedTopicIds.add(tid);
                  chip.classList.add("selected");
                }
              });
            });
          } catch (_err) {
            chipBox.innerHTML = `<span class="form-hint">Unable to load topics.</span>`;
          }

          editPanel.classList.remove("hidden");
        });
      }

      const followBtn = document.getElementById("profile-follow-btn");
      if (followBtn) {
        followBtn.addEventListener("click", async () => {
          try {
            await sg.apiFetch(`/api/users/${profile.id}/follow`, { method: "POST" });
            loadProfile();
          } catch (err) {
            sg.showToast(err.message, "error");
          }
        });
      }
    } catch (err) {
      headerEl.innerHTML = `
        <div class="empty-state">
          <h3>Could Not Load Profile</h3>
          <p>${sg.escapeHtml(err.message)}</p>
        </div>
      `;
    }
  }

  document.getElementById("cancel-edit-profile").addEventListener("click", () => {
    editPanel.classList.add("hidden");
  });

  editForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await sg.apiFetch("/api/users/me", {
        method: "PUT",
        body: JSON.stringify({
          full_name: document.getElementById("edit_full_name").value.trim(),
          college: document.getElementById("edit_college").value.trim(),
          year_of_study: document.getElementById("edit_year").value,
          bio: document.getElementById("edit_bio").value.trim(),
          topic_ids: Array.from(selectedTopicIds).map(Number),
        }),
      });
      sg.showToast("Profile updated!", "success");
      editPanel.classList.add("hidden");
      loadProfile();
    } catch (err) {
      sg.showToast(err.message, "error");
    }
  });

  loadProfile();
});
