import { initHeroScene } from "/static/hero.js?v=4";

function esc(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

const state = {
  userId: 1,
  activeTab: "predictor",
  selectedMovieId: 318,
  posterManifestByMovieId: new Map(),
  sheetW: 2336,
  sheetH: 1744,
  userIds: [],
  featuredUsers: [],
  insightsLoaded: false,
  evaluationLoaded: false,
  heroController: null,
};

const el = {
  heroStage: document.getElementById("hero-stage"),
  workspaceStage: document.getElementById("workspace-stage"),
  heroUserId: document.getElementById("hero-user-id"),
  heroUserBtn: document.getElementById("hero-user-btn"),
  backToHeroBtn: document.getElementById("back-to-hero-btn"),
  userSelect: document.getElementById("user-select"),
  profileHeading: document.getElementById("profile-heading"),
  profileStatsText: document.getElementById("profile-stats-text"),
  profileGenres: document.getElementById("profile-genres"),
  wsAlert: document.getElementById("ws-alert"),
  searchForm: document.getElementById("search-form"),
  searchInput: document.getElementById("search-input"),
  modelSelect: document.getElementById("model-select"),
  searchMatches: document.getElementById("search-matches"),
  predictionResult: document.getElementById("prediction-result"),
  foryouUserLabel: document.getElementById("foryou-user-label"),
  foryouGenre: document.getElementById("foryou-genre"),
  foryouMinRatings: document.getElementById("foryou-min-ratings"),
  foryouLimit: document.getElementById("foryou-limit"),
  foryouGrid: document.getElementById("foryou-grid"),
  insightsContent: document.getElementById("insights-content"),
  evaluationContent: document.getElementById("evaluation-content"),
  profileModal: document.getElementById("profile-modal"),
  modalUserSelect: document.getElementById("modal-user-select"),
  modalFeaturedUsers: document.getElementById("modal-featured-users"),
  modalCloseBtn: document.getElementById("modal-close-btn"),
  modalApplyBtn: document.getElementById("modal-apply-btn"),
};

function showAlert(message) {
  if (!message) {
    el.wsAlert.classList.add("is-hidden");
    el.wsAlert.textContent = "";
    return;
  }
  el.wsAlert.textContent = message;
  el.wsAlert.classList.remove("is-hidden");
}

async function apiGet(path) {
  const res = await fetch(path);
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data?.detail?.message || data?.detail || `Request failed (${res.status})`);
  }
  return data;
}

async function apiPost(path, payload) {
  const res = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data?.detail?.message || data?.detail || `Request failed (${res.status})`);
  }
  return data;
}

function showWorkspace(tabName = "predictor") {
  document.body.classList.remove("mode-hero");
  document.body.classList.add("mode-workspace");
  el.heroStage.classList.add("is-hidden");
  el.workspaceStage.classList.remove("is-hidden");
  if (state.heroController) state.heroController.setHeroActive(false);
  switchTab(tabName);
}

function showHero() {
  document.body.classList.remove("mode-workspace");
  document.body.classList.add("mode-hero");
  el.workspaceStage.classList.add("is-hidden");
  el.heroStage.classList.remove("is-hidden");
  if (state.heroController) state.heroController.setHeroActive(true);
}

function switchTab(tabName) {
  state.activeTab = tabName;
  document.querySelectorAll(".ws-tab").forEach((btn) => {
    const active = btn.dataset.tab === tabName;
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-selected", active ? "true" : "false");
  });
  ["predictor", "for-you", "insights", "evaluation", "about"].forEach((id) => {
    const panel = document.getElementById(`panel-${id}`);
    if (panel) panel.classList.toggle("is-hidden", id !== tabName);
  });

  if (tabName === "for-you") loadRecommendations();
  if (tabName === "insights" && !state.insightsLoaded) loadInsights();
  if (tabName === "evaluation" && !state.evaluationLoaded) loadEvaluation();
}

function renderPosterArt(movie) {
  const meta = state.posterManifestByMovieId.get(Number(movie.movie_id));
  if (meta) {
    const [x, y, w, h] = meta.box;
    const sheetUrl = meta.sheet === "A" ? "/assets/posters_sheet_a.webp" : "/assets/posters_sheet_b.webp";
    const bgSizeX = (state.sheetW / w) * 100;
    const bgSizeY = (state.sheetH / h) * 100;
    const posX = (x / (state.sheetW - w)) * 100;
    const posY = (y / (state.sheetH - h)) * 100;
    return `
      <div class="poster-art" style="
        background-image: url('${sheetUrl}');
        background-size: ${bgSizeX.toFixed(4)}% ${bgSizeY.toFixed(4)}%;
        background-position: ${posX.toFixed(4)}% ${posY.toFixed(4)}%;
      " role="img" aria-label="${esc(movie.title)} poster"></div>
    `;
  }
  const genresText = (movie.genres || []).slice(0, 3).join(" · ") || "Catalogue Entry";
  return `
    <div class="poster-art poster-typographic">
      <div class="pt-year">${esc(movie.year || "—")} · MOVIELENS #${esc(movie.movie_id)}</div>
      <div class="pt-title">${esc(movie.title)}</div>
      <div class="pt-genres">${esc(genresText)}</div>
    </div>
  `;
}

async function setActiveUser(newUserId) {
  state.userId = Number(newUserId);
  el.heroUserId.textContent = String(state.userId);
  el.userSelect.value = String(state.userId);
  el.modalUserSelect.value = String(state.userId);
  el.foryouUserLabel.textContent = `User #${state.userId}`;
  await loadUserProfile(state.userId);
  if (state.heroController) state.heroController.refreshScores(state.userId);
  if (state.selectedMovieId) await runPrediction(state.selectedMovieId);
  if (state.activeTab === "for-you") await loadRecommendations();
}

async function loadUserProfile(userId) {
  try {
    const profile = await apiGet(`/api/v1/users/${userId}`);
    el.profileHeading.textContent = `User #${profile.user_id}`;
    el.profileStatsText.textContent = `${profile.rating_count.toLocaleString()} ratings · Historical mean ★ ${Number(profile.mean_rating).toFixed(2)}/5`;
    const chips = Object.entries(profile.genre_affinities || {})
      .slice(0, 4)
      .map(([g, mean]) => `<span class="badge badge-accent">${esc(g)}: ★ ${Number(mean).toFixed(2)}</span>`)
      .join("");
    el.profileGenres.innerHTML = chips || `<span class="muted">No genre breakdown</span>`;
  } catch (err) {
    showAlert(err.message);
  }
}

async function handleSearch(query) {
  showAlert("");
  try {
    const data = await apiGet(`/api/v1/movies/search?q=${encodeURIComponent(query)}&limit=16`);
    const items = data.items || [];
    if (items.length === 0) {
      el.searchMatches.classList.add("is-hidden");
      el.searchMatches.innerHTML = "";
      el.predictionResult.innerHTML = `
        <div class="empty-state">
          No matching movie found for <strong>${esc(query)}</strong> in MovieLens latest-small.
          Try a partial title, MovieLens ID (e.g., <code>318</code>), or IMDb ID (e.g., <code>tt0111161</code>).
        </div>
      `;
      return;
    }

    if (items.length > 1) {
      el.searchMatches.classList.remove("is-hidden");
      el.searchMatches.innerHTML = items
        .slice(0, 8)
        .map(
          (m, idx) => `
          <button type="button" class="match-btn ${idx === 0 ? "is-selected" : ""}" data-pick-movie="${m.movie_id}">
            <strong>${esc(m.title)}</strong>
            <span>ID ${m.movie_id} · ★ ${Number(m.community_mean || 0).toFixed(2)} (${m.community_count}) · ${esc((m.genres || []).slice(0, 2).join(", "))}</span>
          </button>
        `
        )
        .join("");
    } else {
      el.searchMatches.classList.add("is-hidden");
      el.searchMatches.innerHTML = "";
    }

    await runPrediction(items[0].movie_id);
  } catch (err) {
    showAlert(err.message);
  }
}

async function runPrediction(movieId) {
  state.selectedMovieId = Number(movieId);
  showAlert("");
  try {
    const data = await apiPost("/api/v1/predict", {
      user_id: state.userId,
      movie_id: state.selectedMovieId,
      model_name: el.modelSelect.value,
    });
    renderPredictionResult(data);
  } catch (err) {
    showAlert(err.message);
  }
}

function renderPredictionResult(data) {
  const m = data.movie;
  const imdbUrl = m.imdb_id ? `https://www.imdb.com/title/${encodeURIComponent(m.imdb_id)}/` : null;
  const tagsHtml = (m.tags || []).length
    ? `<div class="tag-list">${m.tags.map((t) => `<span class="tag-pill">${esc(t)}</span>`).join("")}</div>`
    : `<p class="muted" style="margin:6px 0 0;font-size:12px;">No community tags recorded for this movie.</p>`;

  const actualHtml =
    data.actual_rating != null
      ? `
        <div class="kpi-card">
          <div class="kpi-label">Actual Historical Rating (User #${esc(data.user_id)})</div>
          <div class="kpi-value" style="color: var(--positive)">★ ${Number(data.actual_rating).toFixed(1)} / 5</div>
          <div class="kpi-note">${esc(data.actual_rating_source)} · Error |actual−est| = ${Math.abs(data.actual_rating - data.estimate).toFixed(2)}</div>
        </div>
      `
      : `
        <div class="kpi-card">
          <div class="kpi-label">Actual Historical Rating (User #${esc(data.user_id)})</div>
          <div class="kpi-value" style="font-size:18px;color:var(--text-secondary)">Not yet rated</div>
          <div class="kpi-note">User #${esc(data.user_id)} has no observed rating for this movie in MovieLens.</div>
        </div>
      `;

  const fallbackBadge = data.is_fallback
    ? `<span class="badge badge-warning">Fallback Used</span> <span class="muted">${esc(data.fallback_reason || "")}</span>`
    : `<span class="badge badge-positive">Direct Model Estimate</span>`;

  const modelCards = Object.entries(data.predictions_by_model || {})
    .map(
      ([name, val]) => `
      <div class="model-pill-card ${name === data.selected_model ? "is-selected" : ""}">
        <div class="kpi-label">${esc(name)}</div>
        <div class="kpi-value" style="font-size:22px;">★ ${Number(val).toFixed(2)}</div>
        <div class="kpi-note">${name === data.selected_model ? "Selected model" : "Comparator"}</div>
      </div>
    `
    )
    .join("");

  el.predictionResult.innerHTML = `
    <div class="poster-frame">
      ${renderPosterArt(m)}
      <div class="poster-meta-footer">
        <div><strong>MovieLens ID:</strong> ${esc(m.movie_id)}${m.imdb_id ? ` · <strong>IMDb:</strong> ${esc(m.imdb_id)}` : ""}</div>
        <div><strong>Genres:</strong> ${esc((m.genres || []).join(" · ") || "None listed")}</div>
        <div>
          <strong>Community tags</strong> <span class="muted">(historical user tags):</span>
          ${tagsHtml}
        </div>
        ${
          imdbUrl
            ? `<a class="btn-secondary" href="${imdbUrl}" target="_blank" rel="noopener noreferrer">Open on IMDb ↗ (lookup link only)</a>`
            : `<span class="muted">No IMDb link mapped in links.csv</span>`
        }
      </div>
    </div>

    <div>
      <div class="card">
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:12px;">
          <div>
            <span class="badge badge-neutral">${esc(m.year || "Year unknown")}</span>
            <h3 style="font-family:var(--font-serif);font-size:30px;font-weight:400;margin:8px 0 4px;">${esc(m.title)}</h3>
          </div>
          <div>${fallbackBadge}</div>
        </div>

        <div class="kpi-grid" style="margin-top:16px;">
          <div class="kpi-card">
            <div class="kpi-label">Model Estimate (${esc(data.selected_model)})</div>
            <div class="kpi-value" style="color:var(--accent)">★ ${Number(data.estimate).toFixed(2)} / 5</div>
            <div class="kpi-note">0.5–5.0 star scale · User #${esc(data.user_id)}</div>
          </div>
          ${actualHtml}
          <div class="kpi-card">
            <div class="kpi-label">MovieLens Community Average</div>
            <div class="kpi-value">★ ${Number(m.community_mean || 0).toFixed(2)} / 5</div>
            <div class="kpi-note">${Number(m.community_count || 0).toLocaleString()} MovieLens ratings · Not a live IMDb score</div>
          </div>
        </div>
      </div>

      <div class="card">
        <h3>Compare All 4 Models</h3>
        <p class="muted" style="margin:0 0 8px;font-size:13px;">Side-by-side estimates from all trained Phase 1 models for User #${esc(data.user_id)} on this title.</p>
        <div class="model-grid">${modelCards}</div>
      </div>
    </div>
  `;
}

async function loadRecommendations() {
  el.foryouGrid.innerHTML = `<div class="empty-state">Scoring unseen movies with Matrix Factorization (SVD)…</div>`;
  try {
    const genre = el.foryouGenre.value;
    const minRatings = el.foryouMinRatings.value;
    const limit = el.foryouLimit.value;
    const data = await apiGet(
      `/api/v1/recommend/${state.userId}?limit=${limit}&min_ratings=${minRatings}&genre=${encodeURIComponent(genre)}`
    );
    const items = data.items || [];
    if (items.length === 0) {
      el.foryouGrid.innerHTML = `<div class="empty-state">No unseen candidate movies matched your current filters. Try lowering minimum ratings or selecting All Genres.</div>`;
      return;
    }

    el.foryouGrid.innerHTML = items
      .map((entry) => {
        const m = entry.movie;
        const imdbUrl = m.imdb_id ? `https://www.imdb.com/title/${encodeURIComponent(m.imdb_id)}/` : null;
        return `
          <article class="rec-card">
            <div>
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
                <span class="badge badge-neutral">${esc(m.year || "—")}</span>
                <span class="badge badge-accent">SVD Rank</span>
              </div>
              <h3>${esc(m.title)}</h3>
              <p class="muted" style="font-size:12px;margin:0;">${esc((m.genres || []).join(" · ") || "Catalogue")}</p>
              ${(m.tags || []).length ? `<div class="tag-list">${m.tags.slice(0, 3).map((t) => `<span class="tag-pill">${esc(t)}</span>`).join("")}</div>` : ""}
            </div>
            <div>
              <div class="rec-score">★ ${Number(entry.score).toFixed(2)} <span style="font-size:12px;font-weight:500;color:var(--text-secondary)">/ 5 est.</span></div>
              <div class="muted" style="font-size:12px;margin:4px 0 12px;">
                Community avg ★ ${Number(m.community_mean || 0).toFixed(2)} (${m.community_count.toLocaleString()} ratings)
              </div>
              <div class="rec-actions">
                <button type="button" class="btn-primary" style="padding:8px 12px;font-size:12px;" data-inspect-movie="${m.movie_id}">Inspect in Predictor</button>
                ${imdbUrl ? `<a class="btn-secondary" href="${imdbUrl}" target="_blank" rel="noopener noreferrer">IMDb ↗</a>` : ""}
              </div>
            </div>
          </article>
        `;
      })
      .join("");
  } catch (err) {
    showAlert(err.message);
  }
}

async function loadInsights() {
  el.insightsContent.innerHTML = `<div class="empty-state">Loading validated dataset insights…</div>`;
  try {
    const data = await apiGet("/api/v1/insights");
    const r = data.validation_report;

    // Populate genre filter once
    if (el.foryouGenre.options.length <= 1) {
      (data.genre_names || []).forEach((g) => {
        const opt = document.createElement("option");
        opt.value = g;
        opt.textContent = g;
        el.foryouGenre.appendChild(opt);
      });
    }

    const maxDist = Math.max(...data.rating_distribution.map((d) => d.count), 1);
    const distBars = data.rating_distribution
      .map(
        (d) => `
        <div class="bar-row">
          <span>★ ${esc(d.label)}</span>
          <div class="bar-track"><div class="bar-fill" style="width:${((d.count / maxDist) * 100).toFixed(1)}%"></div></div>
          <span>${d.count.toLocaleString()}</span>
        </div>
      `
      )
      .join("");

    const maxGenre = Math.max(...data.genre_summary.map((g) => g.mean), 5);
    const genreBars = data.genre_summary
      .map(
        (g) => `
        <div class="bar-row">
          <span>${esc(g.genre)}</span>
          <div class="bar-track"><div class="bar-fill" style="width:${((g.mean / maxGenre) * 100).toFixed(1)}%"></div></div>
          <span>★ ${g.mean.toFixed(2)}</span>
        </div>
      `
      )
      .join("");

    el.insightsContent.innerHTML = `
      <div class="kpi-grid">
        <div class="kpi-card"><div class="kpi-label">Valid Ratings</div><div class="kpi-value">${r.ratings_valid_rows.toLocaleString()}</div><div class="kpi-note">Excluded invalid rows: ${r.ratings_excluded_rows}</div></div>
        <div class="kpi-card"><div class="kpi-label">Movies</div><div class="kpi-value">${r.movies_count.toLocaleString()}</div><div class="kpi-note">Missing title years filled: ${r.missing_year_count}</div></div>
        <div class="kpi-card"><div class="kpi-label">Users</div><div class="kpi-value">${r.users_count.toLocaleString()}</div><div class="kpi-note">Anonymous profiles</div></div>
        <div class="kpi-card"><div class="kpi-label">Community Tags</div><div class="kpi-value">${r.tags_rows.toLocaleString()}</div><div class="kpi-note">${r.genres_count} genre categories</div></div>
      </div>

      <div class="insights-grid">
        <div class="card">
          <h3>Rating Distribution (0.5–5.0 Stars)</h3>
          ${distBars}
          <details>
            <summary>Show accessible data table</summary>
            <div class="table-wrap">
              <table>
                <thead><tr><th>Rating</th><th>Count</th></tr></thead>
                <tbody>${data.rating_distribution.map((d) => `<tr><td>${esc(d.label)}</td><td>${d.count.toLocaleString()}</td></tr>`).join("")}</tbody>
              </table>
            </div>
          </details>
        </div>

        <div class="card">
          <h3>Average Rating by Genre</h3>
          <p class="muted" style="font-size:12px;margin:0 0 8px;">Descriptive means only; genre averages reflect popularity and selection effects.</p>
          ${genreBars}
          <details>
            <summary>Show accessible data table</summary>
            <div class="table-wrap">
              <table>
                <thead><tr><th>Genre</th><th>Mean</th><th>Ratings</th></tr></thead>
                <tbody>${data.genre_summary.map((g) => `<tr><td>${esc(g.genre)}</td><td>${g.mean.toFixed(3)}</td><td>${g.count.toLocaleString()}</td></tr>`).join("")}</tbody>
              </table>
            </div>
          </details>
        </div>
      </div>

      <div class="insights-grid" style="margin-top:16px;">
        <div class="card">
          <h3>Most-Rated Titles</h3>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Title</th><th>Mean</th><th>Ratings</th></tr></thead>
              <tbody>${data.most_rated.map((m) => `<tr><td>${esc(m.title)}</td><td>★ ${m.mean.toFixed(2)}</td><td>${m.count.toLocaleString()}</td></tr>`).join("")}</tbody>
            </table>
          </div>
        </div>

        <div class="card">
          <h3>Top Community Tags (<code>tags.csv</code>)</h3>
          <p class="muted" style="font-size:12px;margin:0 0 10px;">Community-contributed historical tags from MovieLens users (metadata only).</p>
          <div class="tag-list">
            ${data.top_tags.map((t) => `<span class="tag-pill">${esc(t.tag)} (${t.count})</span>`).join("")}
          </div>
          <h3 style="margin-top:18px;">Sample Merged Records</h3>
          <div class="table-wrap">
            <table>
              <thead><tr><th>User</th><th>Title</th><th>Year</th><th>Rating</th></tr></thead>
              <tbody>${data.sample_rows.slice(0, 6).map((row) => `<tr><td>#${row.user_id}</td><td>${esc(row.title)}</td><td>${row.year}</td><td>${row.rating.toFixed(1)}</td></tr>`).join("")}</tbody>
            </table>
          </div>
        </div>
      </div>
    `;
    state.insightsLoaded = true;
  } catch (err) {
    showAlert(err.message);
  }
}

async function loadEvaluation() {
  el.evaluationContent.innerHTML = `<div class="empty-state">Loading trained model metrics and diagnostic charts…</div>`;
  try {
    const data = await apiGet("/api/v1/evaluation");
    const primaryRows = (data.primary_metrics || [])
      .map(
        (r) => `
        <tr>
          <td>
            <strong>${esc(r.Model)}</strong>
            ${r.Model === data.best_model_name ? `<span class="badge badge-positive">Best RMSE</span>` : ""}
            ${r.supports_personalization ? `<span class="badge badge-accent">Personalized Ranker</span>` : ""}
          </td>
          <td>${Number(r.MAE).toFixed(4)}</td>
          <td>${Number(r.RMSE).toFixed(4)}</td>
          <td>${Number(r.R2).toFixed(4)}</td>
          <td>${r.supports_personalization ? "Yes (user×item)" : "No"}</td>
          <td>${Number(r.sample_count).toLocaleString()}</td>
        </tr>
      `
      )
      .join("");

    const secondaryRows = (data.secondary_metrics || [])
      .map(
        (r) => `
        <tr>
          <td><code>${esc(r.split_kind)}</code></td>
          <td>${esc(r.Model)}</td>
          <td>${Number(r.MAE).toFixed(4)}</td>
          <td>${Number(r.RMSE).toFixed(4)}</td>
          <td>${Number(r.R2).toFixed(4)}</td>
          <td>${Number(r.sample_count).toLocaleString()}</td>
        </tr>
      `
      )
      .join("");

    const chartsHtml = (data.charts || [])
      .map(
        (c) => `
        <figure class="chart-figure">
          <img src="${esc(c.url)}" alt="${esc(c.caption)}" loading="lazy" />
          <figcaption>${esc(c.caption)}</figcaption>
        </figure>
      `
      )
      .join("");

    el.evaluationContent.innerHTML = `
      <div class="provenance-note">
        <strong>Evaluation &amp; Split Caveat</strong>
        <span>
          Primary metrics use an 80/20 random rating-level split (<code>seed=${esc(data.random_state)}</code>, train=${Number(data.train_rows).toLocaleString()}, test=${Number(data.test_rows).toLocaleString()}).
          Because the same users and movies can appear in both partitions, this measures interpolation accuracy—not future temporal forecasting or cold-start generalization.
          Run ID: <code>${esc(data.run_id)}</code> · Dataset SHA-256: <code>${esc(String(data.dataset_fingerprint).slice(0, 16))}…</code>
        </span>
      </div>

      <div class="card">
        <h3>Primary Benchmark (80/20 Random Rating Split)</h3>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Model</th><th>MAE ↓</th><th>RMSE ↓</th><th>R² ↑</th><th>Personalizes Ranking?</th><th>Test Samples</th></tr>
            </thead>
            <tbody>${primaryRows}</tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <h3>Secondary Benchmarks (Temporal &amp; Cold-User Splits)</h3>
        <p class="muted" style="font-size:13px;margin:0 0 10px;">
          Reported separately to quantify temporal drift and cold-user generalization. Notice how Random Forest drops sharply on unseen cold-start users because it depends on historical user rating counts/means.
        </p>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Split Kind</th><th>Model</th><th>MAE ↓</th><th>RMSE ↓</th><th>R² ↑</th><th>Test Samples</th></tr>
            </thead>
            <tbody>${secondaryRows}</tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <h3>Diagnostic &amp; Exploratory Charts (Generated from Run)</h3>
        <div class="charts-gallery">${chartsHtml}</div>
      </div>
    `;
    state.evaluationLoaded = true;
  } catch (err) {
    showAlert(err.message);
  }
}

async function bootstrap() {
  try {
    const postersPromise = apiGet(`/api/v1/posters?user_id=${state.userId}`);
    const heroPromise = postersPromise.then((postersRes) => {
      state.sheetW = postersRes.sheet_width || 2336;
      state.sheetH = postersRes.sheet_height || 1744;
      (postersRes.items || []).forEach((it) => {
        state.posterManifestByMovieId.set(Number(it.movie.movie_id), it);
      });
      return initHeroScene({
        getActiveUserId: () => state.userId,
        initialPosters: postersRes,
        onSelectMovie: async (movieId) => {
          showWorkspace("predictor");
          await runPrediction(movieId);
        },
      });
    });

    const [usersRes, insightsPreview, heroController] = await Promise.all([
      apiGet("/api/v1/users"),
      apiGet("/api/v1/insights"),
      heroPromise,
      loadUserProfile(state.userId),
    ]);

    state.heroController = heroController;
    state.userIds = usersRes.user_ids || [1];
    state.featuredUsers = usersRes.featured_user_ids || [1];

    // Populate user selectors
    const optionsHtml = state.userIds.map((id) => `<option value="${id}">User #${id}</option>`).join("");
    el.userSelect.innerHTML = optionsHtml;
    el.modalUserSelect.innerHTML = optionsHtml;
    el.userSelect.value = String(state.userId);
    el.modalUserSelect.value = String(state.userId);

    el.modalFeaturedUsers.innerHTML =
      `<span class="muted">Active reviewers:</span>` +
      state.featuredUsers
        .map((id) => `<button type="button" class="chip" data-modal-pick-user="${id}">User #${id}</button>`)
        .join("");

    // Populate For You genres eagerly
    (insightsPreview.genre_names || []).forEach((g) => {
      const opt = document.createElement("option");
      opt.value = g;
      opt.textContent = g;
      el.foryouGenre.appendChild(opt);
    });

    await runPrediction(state.selectedMovieId);
  } catch (err) {
    console.error("Initialization error:", err);
    showAlert(`Startup issue: ${err.message}`);
  }
}

// Event bindings
document.querySelectorAll("[data-open-tab]").forEach((btn) => {
  btn.addEventListener("click", () => showWorkspace(btn.dataset.openTab));
});

document.querySelectorAll("[data-genre]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const genre = btn.dataset.genre;
    el.foryouGenre.value = genre;
    showWorkspace("for-you");
  });
});

document.querySelectorAll(".ws-tab").forEach((btn) => {
  btn.addEventListener("click", () => switchTab(btn.dataset.tab));
});

el.backToHeroBtn.addEventListener("click", showHero);

el.userSelect.addEventListener("change", (e) => setActiveUser(e.target.value));
el.modelSelect.addEventListener("change", () => runPrediction(state.selectedMovieId));

el.searchForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const q = el.searchInput.value.trim();
  handleSearch(q);
});

document.querySelectorAll("[data-quick-id]").forEach((btn) => {
  btn.addEventListener("click", () => {
    el.searchMatches.classList.add("is-hidden");
    runPrediction(Number(btn.dataset.quickId));
  });
});

el.searchMatches.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-pick-movie]");
  if (!btn) return;
  el.searchMatches.querySelectorAll(".match-btn").forEach((b) => b.classList.remove("is-selected"));
  btn.classList.add("is-selected");
  runPrediction(Number(btn.dataset.pickMovie));
});

el.foryouGrid.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-inspect-movie]");
  if (!btn) return;
  switchTab("predictor");
  runPrediction(Number(btn.dataset.inspectMovie));
});

[el.foryouGenre, el.foryouMinRatings, el.foryouLimit].forEach((sel) => {
  sel.addEventListener("change", loadRecommendations);
});

el.heroUserBtn.addEventListener("click", () => {
  if (typeof el.profileModal.showModal === "function") {
    el.profileModal.showModal();
  } else {
    showWorkspace("predictor");
  }
});

el.modalCloseBtn.addEventListener("click", () => el.profileModal.close());
el.modalApplyBtn.addEventListener("click", async () => {
  await setActiveUser(el.modalUserSelect.value);
  el.profileModal.close();
});
el.modalFeaturedUsers.addEventListener("click", (e) => {
  const chip = e.target.closest("[data-modal-pick-user]");
  if (!chip) return;
  el.modalUserSelect.value = chip.dataset.modalPickUser;
});

bootstrap();
