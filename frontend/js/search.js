/**
 * Explore, Keyword Search, Subject Filters, and Topic Following Handler
 */

document.addEventListener("studygram:ready", (event) => {
  const sg = window.StudyGram;
  const user = event.detail.user;
  const searchForm = document.getElementById("search-form");
  const searchInput = document.getElementById("search-input");
  const subjectFilter = document.getElementById("subject-filter");
  const clearBtn = document.getElementById("clear-search-btn");
  const topicBar = document.getElementById("topic-follow-bar");
  const resultsGrid = document.getElementById("explore-results");

  const params = new URLSearchParams(window.location.search);
  if (params.get("q")) searchInput.value = params.get("q");
  if (params.get("subject")) subjectFilter.value = params.get("subject");

  async function loadTopics() {
    try {
      const data = await sg.apiFetch("/api/topics");
      const topics = data.topics || [];

      const existingOptions = Array.from(subjectFilter.options).map((o) => o.value);
      topics.forEach((t) => {
        if (!existingOptions.includes(t.name)) {
          const opt = document.createElement("option");
          opt.value = t.name;
          opt.textContent = t.name;
          subjectFilter.appendChild(opt);
        }
      });

      if (params.get("subject")) subjectFilter.value = params.get("subject");

      if (!topics.length) {
        topicBar.innerHTML = `<span class="form-hint">No topics available yet.</span>`;
        return;
      }

      topicBar.innerHTML = topics
        .map(
          (t) => `
          <button type="button" class="chip ${t.is_followed ? "selected" : ""}" data-topic-id="${t.id}">
            <span>${sg.escapeHtml(t.name)}</span>
            <span>${t.is_followed ? "✓" : "+"}</span>
          </button>
        `
        )
        .join("");

      topicBar.querySelectorAll(".chip").forEach((chip) => {
        chip.addEventListener("click", async () => {
          if (!user) {
            sg.showToast("Log in to follow topics and personalize recommendations.", "warning");
            return;
          }
          try {
            const res = await sg.apiFetch(`/api/topics/${chip.dataset.topicId}/follow`, {
              method: "POST",
            });
            chip.classList.toggle("selected", res.followed);
            chip.querySelector("span:last-child").textContent = res.followed ? "✓" : "+";
          } catch (err) {
            sg.showToast(err.message, "error");
          }
        });
      });
    } catch (_err) {
      topicBar.innerHTML = `<span class="form-hint">Connect the Flask backend to load and follow topics.</span>`;
    }
  }

  async function runSearch() {
    resultsGrid.innerHTML = `
      <div class="loading-box" style="grid-column:1 / -1;">
        <div class="spinner"></div>
        <span>Searching approved educational videos...</span>
      </div>
    `;

    const query = new URLSearchParams();
    if (searchInput.value.trim()) query.set("q", searchInput.value.trim());
    if (subjectFilter.value) query.set("subject", subjectFilter.value);

    try {
      const data = await sg.apiFetch(`/api/search?${query.toString()}`);
      const videos = data.videos || [];

      if (!videos.length) {
        resultsGrid.innerHTML = `
          <div class="empty-state" style="grid-column:1 / -1;">
            <h3>No Matching Videos Found</h3>
            <p>Try a broader keyword, clear the subject filter, or check out learning communities.</p>
            <a href="/communities.html" class="btn btn-secondary">Browse Communities</a>
          </div>
        `;
        return;
      }

      resultsGrid.innerHTML = videos.map((v) => sg.renderVideoTile(v)).join("");
    } catch (err) {
      resultsGrid.innerHTML = `
        <div class="empty-state" style="grid-column:1 / -1;">
          <h3>Search Unavailable</h3>
          <p>${sg.escapeHtml(err.message)}</p>
        </div>
      `;
    }
  }

  searchForm.addEventListener("submit", (e) => {
    e.preventDefault();
    runSearch();
  });

  subjectFilter.addEventListener("change", runSearch);

  clearBtn.addEventListener("click", () => {
    searchInput.value = "";
    subjectFilter.value = "";
    runSearch();
  });

  loadTopics();
  runSearch();
});
