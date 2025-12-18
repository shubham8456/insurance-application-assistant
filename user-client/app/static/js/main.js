const API_BASE = "";

function getToken() {
  return localStorage.getItem("access_token") || "";
}

function setToken(token) {
  localStorage.setItem("access_token", token);
}

function clearToken() {
  localStorage.removeItem("access_token");
}

function setUserInfo(user) {
  localStorage.setItem("user_id", String(user.id));
  localStorage.setItem("user_name", user.full_name || user.email || "");
}

function getUserId() {
  const v = localStorage.getItem("user_id");
  return v ? parseInt(v, 10) : null;
}

function getUserName() {
  return localStorage.getItem("user_name") || "";
}

// Helper for authorized fetch
async function apiFetch(path, options = {}) {
  const token = getToken();
  const headers = options.headers || {};
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  headers["Content-Type"] = headers["Content-Type"] || "application/json";
  const resp = await fetch(API_BASE + path, { ...options, headers });
  if (resp.status === 401) {
    clearToken();
    window.location.href = "/static/login.html";
    return;
  }
  return resp;
}

// Page routing based on presence of certain elements
document.addEventListener("DOMContentLoaded", () => {
  if (document.getElementById("login-form")) initLoginPage();
  if (document.getElementById("register-form")) initRegisterPage();
  if (document.getElementById("applications-table")) initDashboardPage();
  if (document.getElementById("application-form")) initApplicationFormPage();
});

function initLoginPage() {
  const form = document.getElementById("login-form");
  const errorEl = document.getElementById("login-error");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorEl.textContent = "";
    const email = document.getElementById("login-email").value;
    const password = document.getElementById("login-password").value;

    const resp = await fetch("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });

    if (!resp.ok) {
      errorEl.textContent = "Invalid credentials";
      return;
    }
    const data = await resp.json();
    setToken(data.access_token);
    
    const meResp = await apiFetch("/users/me");
    if (meResp && meResp.ok) {
      const me = await meResp.json();
      setUserInfo(me);
    }

    window.location.href = "/static/index.html";
  });
}

function initRegisterPage() {
  const form = document.getElementById("register-form");
  const errorEl = document.getElementById("register-error");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorEl.textContent = "";
    const email = document.getElementById("reg-email").value;
    const password = document.getElementById("reg-password").value;
    const full_name = document.getElementById("reg-name").value || null;

    const resp = await fetch("/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password, full_name }),
    });

    if (!resp.ok) {
      errorEl.textContent = "Unable to register (maybe email already in use)";
      return;
    }
    window.location.href = "/static/login.html";
  });
}

function initDashboardPage() {
  const logoutBtn = document.getElementById("logout-btn");
  const newAppBtn = document.getElementById("new-app-btn");
  const greeting = document.getElementById("greeting");

  if (greeting) {
    const name = getUserName();
    if (name) greeting.textContent = `Hello, ${name}`;
  }

  logoutBtn.addEventListener("click", () => {
    clearToken();
    window.location.href = "/static/login.html";
  });

  newAppBtn.addEventListener("click", async () => {
    const type = window.prompt("Enter insurance type (term/health):", "term");
    if (!type) return;
    const resp = await apiFetch("/applications/", {
      method: "POST",
      body: JSON.stringify({ insurance_type: type }),
    });
    if (!resp.ok) return;
    const data = await resp.json();
    window.location.href = `/static/application_form.html?id=${data.id}`;
  });

  loadApplications();
}

async function loadApplications() {
  const tbody = document.getElementById("applications-body");
  tbody.innerHTML = "";

  const resp = await apiFetch("/applications/");
  if (!resp || !resp.ok) return;
  const apps = await resp.json();

  apps.forEach((app) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${app.id}</td>
      <td>${app.insurance_type}</td>
      <td>${app.status}</td>
      <td>${app.created_at || ""}</td>
      <td>
        <button class="btn-secondary" data-id="${app.id}">Open</button>
      </td>
    `;
    tbody.appendChild(tr);
  });

  tbody.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-id]");
    if (!btn) return;
    const id = btn.getAttribute("data-id");
    window.location.href = `/static/application_form.html?id=${id}`;
  });
}

function initApplicationFormPage() {
  const urlParams = new URLSearchParams(window.location.search);
  const appId = urlParams.get("id");
  const greeting = document.getElementById("greeting");

  if (greeting) {
    const name = getUserName();
    if (name) greeting.textContent = `Hello, ${name}`;
  }

  const backBtn = document.getElementById("back-dashboard-btn");
  backBtn.addEventListener("click", () => {
    window.location.href = "/static/index.html";
  });

  document.getElementById("application-id").value = appId || "";

  const saveBtn = document.getElementById("save-form-btn");
  saveBtn.addEventListener("click", onSaveFormClicked);

  // load app details
  if (appId) {
    loadApplicationForm(appId);
  }
}

async function loadApplicationForm(appId) {
  const resp = await apiFetch(`/applications/${appId}`);
  if (!resp || !resp.ok) return;
  const app = await resp.json();
  const status = app.status;

  document.getElementById("insurance-type").value = app.insurance_type;
  const fs = app.form_state || {};

  // Common
  document.getElementById("applicant-name").value = fs.common?.applicant_name || "";
  document.getElementById("applicant-email").value = fs.common?.applicant_email || "";
  document.getElementById("age").value = fs.common?.age || "";

  // Term
  document.getElementById("annual-income").value = fs.term?.annual_income || "";
  document.getElementById("smoker").value =
    fs.term?.smoker === true ? "true" : fs.term?.smoker === false ? "false" : "";
  document.getElementById("sum-assured").value = fs.term?.sum_assured || "";
  document.getElementById("policy-term").value = fs.term?.policy_term || "";

  // Health
  document.getElementById("coverage-members").value = (fs.health?.coverage_members || []).join(", ");
  document.getElementById("member-ages").value = JSON.stringify(fs.health?.member_ages || {});
  document.getElementById("pre-existing-conditions").value =
    (fs.health?.pre_existing_conditions || []).join(", ");
  document.getElementById("sum-insured").value = fs.health?.sum_insured || "";
  document.getElementById("room-rent-limit").value = fs.health?.room_rent_limit || "";

  // Nominee
  document.getElementById("nominee-name").value = fs.common?.nominee_name || "";
  document.getElementById("nominee-relationship").value =
    fs.common?.nominee_relationship || "";

  if (status === "completed" || status === "cancelled") {
    document.getElementById("save-form-btn").disabled = true;
    document.getElementById("save-form-btn").textContent = "Application locked";
    const chatToggle = document.getElementById("chat-toggle-btn");
    if (chatToggle) chatToggle.style.display = "none";
  }
}

async function onSaveFormClicked() {
  const appId = document.getElementById("application-id").value;
  if (!appId) return;

  const fs = buildFormStateFromUI();

  const resp = await apiFetch(`/applications/${appId}/form`, {
    method: "PATCH",
    body: JSON.stringify({ form_state: fs }),
  });
  const statusEl = document.getElementById("form-status");
  if (!resp || !resp.ok) {
    statusEl.textContent = "Failed to save form";
    return;
  }
  statusEl.textContent = "Form saved";
}

function buildFormStateFromUI() {
  const insurance_type = document.getElementById("insurance-type").value;

  const common = {
    insurance_type,
    applicant_name: document.getElementById("applicant-name").value || null,
    applicant_email: document.getElementById("applicant-email").value || null,
    age: parseInt(document.getElementById("age").value || "0", 10) || null,
    nominee_name: document.getElementById("nominee-name").value || null,
    nominee_relationship: document.getElementById("nominee-relationship").value || null,
  };

  const term = {
    annual_income: parseInt(document.getElementById("annual-income").value || "0", 10) || null,
    smoker: (function () {
      const v = document.getElementById("smoker").value;
      if (v === "true") return true;
      if (v === "false") return false;
      return null;
    })(),
    sum_assured: parseInt(document.getElementById("sum-assured").value || "0", 10) || null,
    policy_term: parseInt(document.getElementById("policy-term").value || "0", 10) || null,
  };

  const coverageMembersStr = document.getElementById("coverage-members").value;
  const coverageMembers = coverageMembersStr
    .split(",")
    .map((s) => s.trim())
    .filter((s) => s.length > 0);

  let memberAges = {};
  const memberAgesStr = document.getElementById("member-ages").value;
  if (memberAgesStr) {
    try {
      memberAges = JSON.parse(memberAgesStr);
    } catch {
      memberAges = {};
    }
  }

  const preCondStr = document.getElementById("pre-existing-conditions").value;
  const preConds = preCondStr
    .split(",")
    .map((s) => s.trim())
    .filter((s) => s.length > 0);

  const health = {
    coverage_members: coverageMembers,
    member_ages: memberAges,
    pre_existing_conditions: preConds,
    sum_insured: parseInt(document.getElementById("sum-insured").value || "0", 10) || null,
    room_rent_limit: document.getElementById("room-rent-limit").value || null,
  };

  return { common, term, health };
}
