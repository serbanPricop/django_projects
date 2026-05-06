(function () {
  "use strict";

  const SPINNER_STYLE = `
    @keyframes spin {
      to { transform: rotate(360deg); }
    }
    .spinner {
      display: inline-block;
      width: 16px;
      height: 16px;
      border: 2px solid #ccc;
      border-top-color: #333;
      border-radius: 50%;
      animation: spin 1.5s linear infinite;
      margin-right: 8px;
      vertical-align: middle;
    }
  `;
  const style = document.createElement('style');
  style.textContent = SPINNER_STYLE;
  document.head.appendChild(style);

  const API = "/api/projects/";

  const state = { page: 1, count: 0, next: null, previous: null, pageSize: null };

  const els = {
    fetchBtn: document.getElementById("fetch-btn"),
    addForm: document.getElementById("add-form"),
    addStatus: document.getElementById("add-status"),
    controls: document.getElementById("controls"),
    search: document.getElementById("search"),
    technology: document.getElementById("technology"),
    ordering: document.getElementById("ordering"),
    status: document.getElementById("status"),
    output: document.getElementById("output"),
    pagination: document.getElementById("pagination"),
  };

  function buildQuery() {
    const params = new URLSearchParams();
    if (els.search.value.trim()) params.set("search", els.search.value.trim());
    if (els.technology.value.trim()) params.set("technology", els.technology.value.trim());
    if (els.ordering.value) params.set("ordering", els.ordering.value);
    params.set("page", state.page);
    return params.toString();
  }

  function setStatus(msg, isError) {
    els.status.textContent = msg;
    els.status.classList.toggle("text-danger", !!isError);
    els.status.classList.toggle("text-muted", !isError);
  }

  function startLoadingAnimation() {
    els.status.innerHTML = '<span class="spinner"></span>Loading...';
    els.status.classList.toggle("text-danger", false);
    els.status.classList.toggle("text-muted", true);
  }

  function formatDateRange(start, end) {
    return `${start || "?"} → ${end || "present"}`;
  }

  function renderProjects(items) {
    if (!items.length) {
      els.output.innerHTML = `<div class="col-12 text-muted">No projects match these filters.</div>`;
      return;
    }
    els.output.innerHTML = items
      .map((p) => {
        const tags = (p.technology_list || [])
          .map((t) => `<span class="badge text-bg-secondary me-1">${t}</span>`)
          .join("");
        return `
          <div class="col">
            <div class="card h-100 shadow-sm">
              <div class="card-body d-flex flex-column">
                <h5 class="card-title">${p.name}</h5>
                <h6 class="card-subtitle mb-2 text-muted">${formatDateRange(p.start_date, p.end_date)}</h6>
                <p class="card-text">${p.description || ""}</p>
                <div class="mt-auto pt-3">
                  ${tags}
                </div>
              </div>
            </div>
          </div>
        `;
      })
      .join("");
  }

  function renderPagination() {
    const totalPages = state.pageSize
      ? Math.max(1, Math.ceil(state.count / state.pageSize))
      : 1;
    els.pagination.innerHTML = `
      <button id="prev" class="btn btn-outline-secondary btn-sm" ${state.previous ? "" : "disabled"}>&laquo; Prev</button>
      <span class="text-muted small">Page ${state.page} of ${totalPages} (${state.count} total)</span>
      <button id="next" class="btn btn-outline-secondary btn-sm" ${state.next ? "" : "disabled"}>Next &raquo;</button>
    `;
    const prev = document.getElementById("prev");
    const next = document.getElementById("next");
    if (prev) prev.addEventListener("click", () => { state.page = Math.max(1, state.page - 1); fetchData(); });
    if (next) next.addEventListener("click", () => { state.page += 1; fetchData(); });
  }

  let inflight = 0;
  async function fetchData() {
    const reqId = ++inflight;
    const startTime = Date.now();
    startLoadingAnimation();
    try {
      const resp = await fetch(`${API}?${buildQuery()}`, {
        headers: { Accept: "application/json" },
      });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      if (reqId !== inflight) return;
      
      // Ensure spinner shows for at least 500ms
      const elapsed = Date.now() - startTime;
      if (elapsed < 500) {
        await new Promise(resolve => setTimeout(resolve, 500 - elapsed));
      }
      
      state.count = data.count || 0;
      state.next = data.next;
      state.previous = data.previous;
      if (!state.previous && data.results) state.pageSize = data.results.length;
      els.controls.classList.remove("d-none");
      renderProjects(data.results || []);
      renderPagination();
      setStatus(`${state.count} project(s) found.`);
    } catch (err) {
      if (reqId !== inflight) return;
      
      // Ensure spinner shows for at least 500ms
      const elapsed = Date.now() - startTime;
      if (elapsed < 500) {
        await new Promise(resolve => setTimeout(resolve, 500 - elapsed));
      }

      setStatus(`Failed to load projects: ${err.message}`, true);
      els.output.innerHTML = "";
      els.pagination.innerHTML = "";
    }
  }

  function debounce(fn, ms) {
    let t;
    return function (...args) {
      clearTimeout(t);
      t = setTimeout(() => {
        startLoadingAnimation();
        fn.apply(this, args);
      }, ms);
    };
  }

  function resetAndFetch() {
    state.page = 1;
    fetchData();
  }

  function setupListeners() {
    els.fetchBtn.addEventListener("click",() => {
      state.page = 1;
      fetchData();
    }); 
    els.search.addEventListener("input", debounce(resetAndFetch, 500));
    els.technology.addEventListener("input", debounce(resetAndFetch, 500));
    els.ordering.addEventListener("change", resetAndFetch);
  }

  setupListeners();
})();
