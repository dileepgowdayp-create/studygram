/**
 * Subject & Branch Learning Communities Handler
 */

document.addEventListener("studygram:ready", (event) => {
  const sg = window.StudyGram;
  const user = event.detail.user;
  const grid = document.getElementById("communities-grid");
  const detailPanel = document.getElementById("community-detail-panel");
  const detailTitle = document.getElementById("community-detail-title");
  const detailDesc = document.getElementById("community-detail-desc");
  const postsGrid = document.getElementById("community-posts-grid");
  const membersList = document.getElementById("community-members-list");

  let filterMode = "all";
  let allCommunities = [];

  function renderCommunities() {
    const items =
      filterMode === "mine"
        ? allCommunities.filter((c) => c.is_member)
        : allCommunities;

    if (!items.length) {
      grid.innerHTML = `
        <div class="empty-state" style="grid-column:1 / -1;">
          <h3>${filterMode === "mine" ? "You Haven't Joined Any Communities Yet" : "No Communities Available"}</h3>
          <p>Join subject communities to discover focused posts and fellow learners.</p>
        </div>
      `;
      return;
    }

    grid.innerHTML = items
      .map(
        (c) => `
        <article class="card card-hover" style="display:flex;flex-direction:column;justify-content:space-between;gap:14px;">
          <div>
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;">
              <span class="badge badge-purple">${sg.escapeHtml(c.domain_name || "Topic")}</span>
              <span class="creator-sub">${c.member_count ?? 0} members</span>
            </div>
            <h3 style="margin:0 0 6px;font-size:1.1rem;">${sg.escapeHtml(c.name)}</h3>
            <p class="page-subtitle" style="margin:0;">${sg.escapeHtml(c.description || "")}</p>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button type="button" class="btn btn-secondary btn-sm view-comm-btn" data-comm-id="${c.id}">
              View Posts &amp; Members
            </button>
            <button type="button" class="btn btn-sm ${c.is_member ? "btn-outline" : "btn-primary"} toggle-join-btn" data-comm-id="${c.id}" data-joined="${c.is_member ? "1" : "0"}">
              ${c.is_member ? "Leave" : "Join"}
            </button>
          </div>
        </article>
      `
      )
      .join("");

    grid.querySelectorAll(".toggle-join-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (!user) {
          sg.showToast("Please log in to join learning communities.", "warning");
          return;
        }
        const joined = btn.dataset.joined === "1";
        const action = joined ? "leave" : "join";
        try {
          await sg.apiFetch(`/api/communities/${btn.dataset.commId}/${action}`, {
            method: "POST",
          });
          sg.showToast(joined ? "Left community." : "Joined community!", "success");
          loadCommunities();
        } catch (err) {
          sg.showToast(err.message, "error");
        }
      });
    });

    grid.querySelectorAll(".view-comm-btn").forEach((btn) => {
      btn.addEventListener("click", () => openCommunityDetail(btn.dataset.commId));
    });
  }

  async function openCommunityDetail(commId) {
    try {
      const data = await sg.apiFetch(`/api/communities/${encodeURIComponent(commId)}`);
      const comm = data.community;
      const posts = data.videos || [];
      const members = data.members || [];

      detailTitle.textContent = comm.name;
      detailDesc.textContent = comm.description || "";

      postsGrid.innerHTML = posts.length
        ? posts.map((v) => sg.renderVideoTile(v)).join("")
        : `<div class="empty-state" style="grid-column:1 / -1;"><p>No approved posts in this community yet.</p></div>`;

      membersList.innerHTML = members.length
        ? members
            .map(
              (m) => `
              <a href="/profile.html?user_id=${encodeURIComponent(m.id)}" class="card card-hover" style="display:flex;align-items:center;gap:12px;text-decoration:none;color:inherit;padding:14px;">
                <img class="creator-avatar" src="${sg.escapeHtml(m.avatar_url || "/assets/default-avatar.svg")}" alt="${sg.escapeHtml(m.full_name)}">
                <div>
                  <div class="creator-name">${sg.escapeHtml(m.full_name)}</div>
                  <div class="creator-sub">${sg.escapeHtml(m.college || "")} • ${sg.escapeHtml(m.year_of_study || "")}</div>
                </div>
              </a>
            `
            )
            .join("")
        : `<p class="page-subtitle">No members yet.</p>`;

      detailPanel.classList.remove("hidden");
      detailPanel.scrollIntoView({ behavior: "smooth" });
    } catch (err) {
      sg.showToast(err.message, "error");
    }
  }

  async function loadCommunities() {
    try {
      const data = await sg.apiFetch("/api/communities");
      allCommunities = data.communities || [];
      renderCommunities();
    } catch (err) {
      grid.innerHTML = `
        <div class="empty-state" style="grid-column:1 / -1;">
          <h3>Unable to Load Communities</h3>
          <p>${sg.escapeHtml(err.message)}</p>
        </div>
      `;
    }
  }

  document.querySelectorAll("[data-comm-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-comm-filter]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      filterMode = btn.dataset.commFilter;
      renderCommunities();
    });
  });

  document.getElementById("close-community-detail").addEventListener("click", () => {
    detailPanel.classList.add("hidden");
  });

  const postsTab = document.getElementById("comm-subtab-posts");
  const membersTab = document.getElementById("comm-subtab-members");
  postsTab.addEventListener("click", () => {
    postsTab.classList.add("active");
    membersTab.classList.remove("active");
    postsGrid.classList.remove("hidden");
    membersList.classList.add("hidden");
  });
  membersTab.addEventListener("click", () => {
    membersTab.classList.add("active");
    postsTab.classList.remove("active");
    membersList.classList.remove("hidden");
    postsGrid.classList.add("hidden");
  });

  loadCommunities();
});
