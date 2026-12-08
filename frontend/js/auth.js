/**
 * Student Registration and Login Handler
 */

document.addEventListener("DOMContentLoaded", () => {
  const sg = window.StudyGram;

  // ---------- Registration Page ----------
  const registerForm = document.getElementById("register-form");
  if (registerForm) {
    const domainSelect = document.getElementById("domain_id");
    const interestBox = document.getElementById("interest-chips");
    const avatarInput = document.getElementById("avatar");
    const avatarPreview = document.getElementById("avatar-preview");
    const alertBox = document.getElementById("register-alert");
    const selectedTopicIds = new Set();

    const showAlert = (msg) => {
      alertBox.textContent = msg;
      alertBox.classList.remove("hidden");
    };

    if (avatarInput && avatarPreview) {
      avatarInput.addEventListener("change", () => {
        const file = avatarInput.files[0];
        if (file) {
          avatarPreview.src = URL.createObjectURL(file);
        }
      });
    }

    (async () => {
      try {
        const catalog = await sg.apiFetch("/api/communities/catalog");
        const domains = catalog.domains || [];
        const topics = catalog.topics || [];

        domainSelect.innerHTML = `<option value="">Select your branch</option>` +
          domains.map((d) => `<option value="${d.id}">${sg.escapeHtml(d.name)}</option>`).join("");

        if (topics.length) {
          interestBox.innerHTML = topics
            .map(
              (t) =>
                `<button type="button" class="chip" data-topic-id="${t.id}">${sg.escapeHtml(t.name)}</button>`
            )
            .join("");
          interestBox.querySelectorAll(".chip").forEach((chip) => {
            chip.addEventListener("click", () => {
              const id = chip.dataset.topicId;
              if (selectedTopicIds.has(id)) {
                selectedTopicIds.delete(id);
                chip.classList.remove("selected");
              } else {
                selectedTopicIds.add(id);
                chip.classList.add("selected");
              }
            });
          });
        } else {
          interestBox.innerHTML = `<span class="form-hint">Topics will load once database seed data is initialized.</span>`;
        }
      } catch (_err) {
        domainSelect.innerHTML = `<option value="">Backend API not connected yet</option>`;
        interestBox.innerHTML = `<span class="form-hint">Start the Flask backend and initialize the database to load topics.</span>`;
      }
    })();

    registerForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      alertBox.classList.add("hidden");

      const fullName = document.getElementById("full_name").value.trim();
      const email = document.getElementById("email").value.trim();
      const password = document.getElementById("password").value;
      const confirmPassword = document.getElementById("confirm_password").value;
      const college = document.getElementById("college").value.trim();
      const domainId = domainSelect.value;
      const yearOfStudy = document.getElementById("year_of_study").value;

      if (!fullName || !email || !password || !college || !domainId || !yearOfStudy) {
        showAlert("Please fill in all required fields.");
        return;
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        showAlert("Please enter a valid email address.");
        return;
      }
      if (password.length < 6) {
        showAlert("Password must be at least 6 characters long.");
        return;
      }
      if (password !== confirmPassword) {
        showAlert("Passwords do not match.");
        return;
      }

      const formData = new FormData();
      formData.append("full_name", fullName);
      formData.append("email", email);
      formData.append("password", password);
      formData.append("confirm_password", confirmPassword);
      formData.append("college", college);
      formData.append("domain_id", domainId);
      formData.append("year_of_study", yearOfStudy);
      formData.append("topic_ids", Array.from(selectedTopicIds).join(","));
      if (avatarInput.files[0]) {
        formData.append("avatar", avatarInput.files[0]);
      }

      const btn = document.getElementById("register-btn");
      btn.disabled = true;
      btn.textContent = "Creating Account...";

      try {
        await sg.apiFetch("/api/auth/register", {
          method: "POST",
          body: formData,
        });
        sg.showToast("Registration successful! Redirecting to your feed...", "success");
        window.location.href = "/feed.html";
      } catch (err) {
        showAlert(err.message);
      } finally {
        btn.disabled = false;
        btn.textContent = "Create Student Account";
      }
    });
  }

  // ---------- Login Page ----------
  const loginForm = document.getElementById("login-form");
  if (loginForm) {
    const alertBox = document.getElementById("login-alert");

    loginForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      alertBox.classList.add("hidden");

      const email = document.getElementById("login_email").value.trim();
      const password = document.getElementById("login_password").value;

      if (!email || !password) {
        alertBox.textContent = "Please enter both your email and password.";
        alertBox.classList.remove("hidden");
        return;
      }

      const btn = document.getElementById("login-btn");
      btn.disabled = true;
      btn.textContent = "Signing In...";

      try {
        await sg.apiFetch("/api/auth/login", {
          method: "POST",
          body: JSON.stringify({ email, password }),
        });
        sg.showToast("Welcome back to StudyGram!", "success");
        window.location.href = "/feed.html";
      } catch (err) {
        alertBox.textContent = err.message;
        alertBox.classList.remove("hidden");
      } finally {
        btn.disabled = false;
        btn.textContent = "Log In";
      }
    });
  }
});
