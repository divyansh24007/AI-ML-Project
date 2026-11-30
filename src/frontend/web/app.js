import { initHeroScene } from "/static/hero.js?v=6";

function esc(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function industryBadgeClass(industry) {
  if (industry === "Bollywood") return "badge-bollywood";
  if (industry === "South Indian") return "badge-south";
  if (industry === "Hollywood") return "badge-hollywood";
  return "badge-neutral";
}

function industryLabel(industry) {
  return industry === "Global" ? "Global Cinema" : String(industry || "Global Cinema");
}

const state = {
  activeTab: "predictor",
  selectedMovieId: 210001, // Oppenheimer (2023) default studio showcase selection
  posterManifestByMovieId: new Map(),
  sheetW: 2336,
  sheetH: 1744,
  insightsLoaded: false,
  evaluationLoaded: false,
  heroController: null,
  autocompleteTimer: null,
  spotlightTimer: null,
};

const el = {
  heroStage: document.getElementById("hero-stage"),
  workspaceStage: document.getElementById("workspace-stage"),
  backToHeroBtn: document.getElementById("back-to-hero-btn"),
  heroSearchBtn: document.getElementById("hero-search-btn"),
  studioDatasetBadge: document.getElementById("studio-dataset-badge"),
  wsAlert: document.getElementById("ws-alert"),
  searchForm: document.getElementById("search-form"),
  searchInput: document.getElementById("search-input"),
  searchIndustry: document.getElementById("search-industry"),
  modelSelect: document.getElementById("model-select"),
  liveAutocomplete: document.getElementById("live-autocomplete"),
  searchMatches: document.getElementById("search-matches"),
  predictionResult: document.getElementById("prediction-result"),
  discoverIndustry: document.getElementById("discover-industry"),
  discoverGenre: document.getElementById("discover-genre"),
  discoverEra: document.getElementById("discover-era"),
  discoverMinRatings: document.getElementById("discover-min-ratings"),
  discoverSort: document.getElementById("discover-sort"),
  discoverGrid: document.getElementById("discover-grid"),
  insightsContent: document.getElementById("insights-content"),
  evaluationContent: document.getElementById("evaluation-content"),
  spotlightModal: document.getElementById("spotlight-modal"),
  spotlightCloseBtn: document.getElementById("spotlight-close-btn"),
  spotlightInput: document.getElementById("spotlight-input"),
  spotlightResults: document.getElementById("spotlight-results"),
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
  ["predictor", "discover", "insights", "evaluation", "about"].forEach((id) => {
    const panel = document.getElementById(`panel-${id}`);
    if (panel) panel.classList.toggle("is-hidden", id !== tabName);
  });

  if (tabName === "discover") loadDiscover();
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
  const tagLine = movie.industry === "Global" ? "MOVIELENS" : String(movie.industry || "CATALOG").toUpperCase();
  return `
    <div class="poster-art poster-typographic ${movie.industry === "Bollywood" ? "is-bollywood" : ""}">
      <div class="pt-year">${esc(movie.year || "—")} · ${esc(tagLine)} #${esc(movie.movie_id)}</div>
      <div class="pt-title">${esc(movie.title)}</div>
      <div class="pt-genres">${esc(genresText)}</div>
    </div>
  `;
}

async function handleSearch(query) {
  showAlert("");
  el.liveAutocomplete.classList.add("is-hidden");
  try {
    const industry = el.searchIndustry.value;
    const data = await apiGet(
      `/api/v1/movies/search?q=${encodeURIComponent(query)}&industry=${encodeURIComponent(industry)}&limit=16`
    );
    const items = data.items || [];
    if (items.length === 0) {
      el.searchMatches.classList.add("is-hidden");
      el.searchMatches.innerHTML = "";
      el.predictionResult.innerHTML = `
        <div class="empty-state">
          No matching movie found for <strong>${esc(query)}</strong> in ${esc(industry === "All" ? "the catalogue" : industry)}.
          Try another title (e.g., <code>Oppenheimer</code>, <code>RRR</code>, <code>3 Idiots</code>, <code>Inception</code>) or IMDb ID (e.g., <code>tt15398776</code>).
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
            <span>${esc(m.industry)} · ★ ${Number(m.community_mean || 0).toFixed(2)} (${m.community_count}) · ${esc((m.genres || []).slice(0, 2).join(", "))}</span>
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
    : `<p class="muted" style="margin:4px 0 0;font-size:12px;">No community tags recorded for this title.</p>`;

  const fallbackBadge = data.is_fallback
    ? `<span class="badge badge-warning">Cold-Start Fallback</span>`
    : `<span class="badge badge-positive">${esc(data.confidence_label)}</span>`;

  const industryBadge = `<span class="badge ${industryBadgeClass(m.industry)}">${esc(industryLabel(m.industry))}</span>`;

  const starFillPct = Math.max(0, Math.min(100, ((data.estimate - 0.5) / 4.5) * 100));
  const commAvg = Number(m.community_mean || 0);

  const modelOrder = [
    "Ensemble Consensus",
    "Matrix Factorization (SVD)",
    "Ridge Regression",
    "Random Forest Regressor",
    "Global Mean Baseline",
  ];

  const modelRowsHtml = modelOrder
    .filter((name) => data.predictions_by_model && data.predictions_by_model[name] != null)
    .map((name) => {
      const score = Number(data.predictions_by_model[name]);
      const delta = score - commAvg;
      const deltaLabel = m.community_count > 0 ? `${delta >= 0 ? "+" : ""}${delta.toFixed(2)} vs avg` : "";
      const fillPct = Math.max(4, Math.min(100, ((score - 0.5) / 4.5) * 100));
      const desc = data.model_explanations?.[name] || "";
      const isSelected = name === data.selected_model;
      return `
        <div class="model-row-card ${isSelected ? "is-selected" : ""}">
          <div class="model-row-head">
            <div>
              <strong>${esc(name)}</strong>
              ${isSelected ? `<span class="badge badge-accent" style="margin-left:6px;">Active</span>` : ""}
            </div>
            <div>
              <span class="model-row-score">★ ${score.toFixed(2)}</span>
              ${deltaLabel ? `<span class="model-row-delta">${esc(deltaLabel)}</span>` : ""}
            </div>
          </div>
          <div class="star-meter"><div class="star-meter-fill" style="width:${fillPct.toFixed(1)}%"></div></div>
          <p class="model-row-desc">${esc(desc)}</p>
        </div>
      `;
    })
    .join("");

  const similarHtml = (data.similar_movies || []).length
    ? `
      <div class="card">
        <h3>Similar Movies in SVD Latent Space</h3>
        <p class="muted" style="margin:0 0 8px;font-size:13px;">
          Nearest neighbors computed from cosine similarity across Matrix Factorization's 20 learned item dimensions.
        </p>
        <div class="similar-grid">
          ${data.similar_movies
            .map(
              (s) => `
              <button type="button" class="similar-card" data-jump-movie="${s.movie.movie_id}">
                <div>
                  <div style="display:flex;justify-content:space-between;gap:6px;align-items:center;">
                    <span class="badge ${industryBadgeClass(s.movie.industry)}">${esc(s.movie.industry)}</span>
                    <span class="muted" style="font-size:11px;">${Math.round(s.similarity * 100)}% match</span>
                  </div>
                  <strong style="display:block;margin-top:8px;font-size:13px;line-height:1.3;">${esc(s.movie.title)}</strong>
                </div>
                <div style="font-size:12px;color:var(--accent);font-weight:600;">
                  Est ★ ${Number(s.predicted_rating).toFixed(2)} · Avg ★ ${Number(s.movie.community_mean || 0).toFixed(2)}
                </div>
              </button>
            `
            )
            .join("")}
        </div>
      </div>
    `
    : "";

  el.predictionResult.innerHTML = `
    <div class="poster-frame">
      ${renderPosterArt(m)}
      <div class="poster-meta-footer">
        <div style="display:flex;gap:6px;flex-wrap:wrap;">${industryBadge}<span class="badge badge-neutral">${esc(m.year || "Year unknown")}</span></div>
        <div><strong>MovieLens ID:</strong> ${esc(m.movie_id)}${m.imdb_id ? ` · <strong>IMDb:</strong> ${esc(m.imdb_id)}` : ""}</div>
        <div><strong>Genres:</strong> ${esc((m.genres || []).join(" · ") || "None listed")}</div>
        <div>
          <strong>Community tags:</strong>
          ${tagsHtml}
        </div>
        ${
          imdbUrl
            ? `<a class="btn-secondary" href="${imdbUrl}" target="_blank" rel="noopener noreferrer">Open on IMDb ↗ (lookup link)</a>`
            : `<span class="muted">No IMDb link mapped</span>`
        }
      </div>
    </div>

    <div>
      <div class="card verdict-hero">
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:12px;">
          <div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              ${industryBadge}
              <span class="badge badge-accent">${esc(data.verdict_tier)}</span>
              ${fallbackBadge}
            </div>
            <h3 style="font-family:var(--font-serif);font-size:32px;font-weight:400;margin:10px 0 4px;">${esc(m.title)}</h3>
            ${data.fallback_reason ? `<p class="muted" style="margin:4px 0 0;font-size:12px;">${esc(data.fallback_reason)}</p>` : ""}
          </div>
        </div>

        <div class="kpi-grid" style="margin-top:16px;">
          <div class="kpi-card is-primary">
            <div class="kpi-label">Selected ML Prediction (${esc(data.selected_model)})</div>
            <div class="kpi-value" style="color:var(--accent)">★ ${Number(data.estimate).toFixed(2)} <span style="font-size:15px;color:var(--text-secondary)">/ 5.0</span></div>
            <div class="star-meter"><div class="star-meter-fill" style="width:${starFillPct.toFixed(1)}%"></div></div>
            <div class="kpi-note">Neutral audience-level estimate (0.5–5.0 scale)</div>
          </div>

          <div class="kpi-card">
            <div class="kpi-label">3-Model Consensus (SVD + Ridge + RF)</div>
            <div class="kpi-value">★ ${Number(data.consensus_rating).toFixed(2)} <span style="font-size:15px;color:var(--text-secondary)">/ 5.0</span></div>
            <div class="kpi-note">Combined average across trained ML regressors</div>
          </div>

          <div class="kpi-card">
            <div class="kpi-label">Dataset Community Average</div>
            <div class="kpi-value">★ ${commAvg.toFixed(2)} <span style="font-size:15px;color:var(--text-secondary)">/ 5.0</span></div>
            <div class="kpi-note">${Number(m.community_count || 0).toLocaleString()} historical ratings · Not a live IMDb score</div>
          </div>
        </div>
      </div>

      <div class="card">
        <h3>Model-by-Model Rating Breakdown</h3>
        <p class="muted" style="margin:0;font-size:13px;">
          Each algorithm estimates the expected rating differently—regularized models shrink low-sample movies gently toward the genre/dataset mean.
        </p>
        <div class="model-breakdown-list">${modelRowsHtml}</div>
      </div>

      ${similarHtml}
    </div>
  `;
}

async function loadDiscover() {
  el.discoverGrid.innerHTML = `<div class="empty-state">Ranking movies across the catalogue…</div>`;
  try {
    const industry = el.discoverIndustry.value;
    const genre = el.discoverGenre.value;
    const era = el.discoverEra.value;
    const minRatings = el.discoverMinRatings.value;
    const sortBy = el.discoverSort.value;
    const data = await apiGet(
      `/api/v1/discover?limit=16&min_ratings=${minRatings}&industry=${encodeURIComponent(industry)}&genre=${encodeURIComponent(genre)}&era=${encodeURIComponent(era)}&sort_by=${encodeURIComponent(sortBy)}`
    );
    const items = data.items || [];
    if (items.length === 0) {
      el.discoverGrid.innerHTML = `<div class="empty-state">No movies matched your filters. Try lowering minimum ratings or selecting All Genres/Eras.</div>`;
      return;
    }

    el.discoverGrid.innerHTML = items
      .map((entry) => {
        const m = entry.movie;
        const imdbUrl = m.imdb_id ? `https://www.imdb.com/title/${encodeURIComponent(m.imdb_id)}/` : null;
        return `
          <article class="rec-card">
            <div>
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
                <span class="badge ${industryBadgeClass(m.industry)}">${esc(m.industry)}</span>
                <span class="badge badge-neutral">${esc(m.year || "—")}</span>
              </div>
              <h3>${esc(m.title)}</h3>
              <p class="muted" style="font-size:12px;margin:0;">${esc((m.genres || []).join(" · ") || "Catalogue")}</p>
              ${(m.tags || []).length ? `<div class="tag-list">${m.tags.slice(0, 3).map((t) => `<span class="tag-pill">${esc(t)}</span>`).join("")}</div>` : ""}
            </div>
            <div>
              <div class="rec-score">★ ${Number(entry.score).toFixed(2)} <span style="font-size:12px;font-weight:500;color:var(--text-secondary)">/ 5 (${esc(entry.model_name)})</span></div>
              <div class="muted" style="font-size:12px;margin:4px 0 12px;">
                Dataset avg ★ ${Number(m.community_mean || 0).toFixed(2)} (${m.community_count.toLocaleString()} ratings)
              </div>
              <div class="rec-actions">
                <button type="button" class="btn-primary" style="padding:8px 12px;font-size:12px;" data-inspect-movie="${m.movie_id}">Analyze in Predictor</button>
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

    const renderHighlightCard = (titleText, rows) => `
      <div class="card">
        <h3>${esc(titleText)}</h3>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Title</th><th>Mean</th><th>Ratings</th></tr></thead>
            <tbody>${(rows || []).map((m) => `<tr><td>${esc(m.title)}</td><td>★ ${m.mean.toFixed(2)}</td><td>${m.count.toLocaleString()}</td></tr>`).join("")}</tbody>
          </table>
        </div>
      </div>
    `;

    el.insightsContent.innerHTML = `
      <div class="kpi-grid">
        <div class="kpi-card"><div class="kpi-label">Total Valid Ratings</div><div class="kpi-value">${r.ratings_valid_rows.toLocaleString()}</div><div class="kpi-note">Includes ${r.extension_ratings_count.toLocaleString()} extension ratings</div></div>
        <div class="kpi-card"><div class="kpi-label">Total Movies</div><div class="kpi-value">${r.movies_count.toLocaleString()}</div><div class="kpi-note">MovieLens + regional &amp; modern extensions</div></div>
        <div class="kpi-card"><div class="kpi-label">Hollywood · South · Bollywood</div><div class="kpi-value" style="color:var(--accent);font-size:20px;">${r.hollywood_movies_count} · ${r.south_movies_count} · ${r.bollywood_movies_count}</div><div class="kpi-note">Curated modern &amp; regional titles</div></div>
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
          <p class="muted" style="font-size:12px;margin:0 0 8px;">Descriptive means only across MovieLens + extended ratings.</p>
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
        ${renderHighlightCard("New Hollywood Highlights (2019–2024)", data.hollywood_highlights)}
        ${renderHighlightCard("South Indian Cinema Highlights", data.south_highlights)}
      </div>

      <div class="insights-grid" style="margin-top:16px;">
        ${renderHighlightCard("Bollywood Cinema Highlights", data.bollywood_highlights)}

        <div class="card">
          <h3>Most-Rated Titles Overall &amp; Top Tags</h3>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Title</th><th>Industry</th><th>Mean</th><th>Ratings</th></tr></thead>
              <tbody>${data.most_rated.slice(0, 8).map((m) => `<tr><td>${esc(m.title)}</td><td>${esc(m.industry)}</td><td>★ ${m.mean.toFixed(2)}</td><td>${m.count.toLocaleString()}</td></tr>`).join("")}</tbody>
            </table>
          </div>
          <h3 style="margin-top:16px;">Top Community Tags</h3>
          <div class="tag-list">
            ${data.top_tags.map((t) => `<span class="tag-pill">${esc(t.tag)} (${t.count})</span>`).join("")}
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
            ${r.supports_latent_similarity ? `<span class="badge badge-accent">20D Latent Similarity</span>` : ""}
          </td>
          <td>${Number(r.MAE).toFixed(4)}</td>
          <td>${Number(r.RMSE).toFixed(4)}</td>
          <td>${Number(r.R2).toFixed(4)}</td>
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
          Run ID: <code>${esc(data.run_id)}</code> · Dataset SHA-256: <code>${esc(String(data.dataset_fingerprint).slice(0, 16))}…</code>
        </span>
      </div>

      <div class="card">
        <h3>Primary Benchmark (80/20 Random Rating Split)</h3>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Model</th><th>MAE ↓</th><th>RMSE ↓</th><th>R² ↑</th><th>Test Samples</th></tr>
            </thead>
            <tbody>${primaryRows}</tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <h3>Secondary Benchmarks (Temporal &amp; Cold-User Splits)</h3>
        <p class="muted" style="font-size:13px;margin:0 0 10px;">
          Reported separately to quantify temporal drift and cold-start generalization.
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
        <h3>Diagnostic &amp; Exploratory Charts</h3>
        <div class="charts-gallery">${chartsHtml}</div>
      </div>
    `;
    state.evaluationLoaded = true;
  } catch (err) {
    showAlert(err.message);
  }
}

async function renderAutocomplete(query, targetEl, onPick) {
  if (!query || query.trim().length < 2) {
    targetEl.classList.add("is-hidden");
    targetEl.innerHTML = "";
    return;
  }
  try {
    const industry = targetEl === el.liveAutocomplete ? el.searchIndustry.value : "All";
    const data = await apiGet(
      `/api/v1/movies/search?q=${encodeURIComponent(query.trim())}&industry=${encodeURIComponent(industry)}&limit=8`
    );
    const items = data.items || [];
    if (items.length === 0) {
      targetEl.innerHTML = `<div class="ac-item" style="cursor:default;"><span class="muted">No matching movie found.</span></div>`;
      targetEl.classList.remove("is-hidden");
      return;
    }
    targetEl.innerHTML = items
      .map(
        (m) => `
        <button type="button" class="ac-item" data-ac-id="${m.movie_id}">
          <div>
            <strong>${esc(m.title)}</strong>
            <div class="muted" style="font-size:11px;">${esc((m.genres || []).slice(0, 3).join(" · "))}</div>
          </div>
          <div style="display:flex;align-items:center;gap:8px;flex-shrink:0;">
            <span class="badge ${industryBadgeClass(m.industry)}">${esc(m.industry)}</span>
            <span style="font-size:12px;color:var(--accent);font-weight:600;">★ ${Number(m.community_mean || 0).toFixed(2)}</span>
          </div>
        </button>
      `
      )
      .join("");
    targetEl.classList.remove("is-hidden");
    targetEl.querySelectorAll("[data-ac-id]").forEach((btn) => {
      btn.addEventListener("click", () => onPick(Number(btn.dataset.acId)));
    });
  } catch (err) {
    console.warn("Autocomplete failed:", err);
  }
}

async function bootstrap() {
  try {
    const postersPromise = apiGet("/api/v1/posters");
    const heroPromise = postersPromise.then((postersRes) => {
      state.sheetW = postersRes.sheet_width || 2336;
      state.sheetH = postersRes.sheet_height || 1744;
      (postersRes.items || []).forEach((it) => {
        state.posterManifestByMovieId.set(Number(it.movie.movie_id), it);
      });
      return initHeroScene({
        initialPosters: postersRes,
        onSelectMovie: async (movieId) => {
          showWorkspace("predictor");
          await runPrediction(movieId);
        },
      });
    });

    const [insightsPreview, heroController] = await Promise.all([
      apiGet("/api/v1/insights"),
      heroPromise,
    ]);

    state.heroController = heroController;
    const r = insightsPreview.validation_report;
    if (el.studioDatasetBadge && r) {
      el.studioDatasetBadge.textContent = `${r.movies_count.toLocaleString()} Movies · Hollywood ${r.hollywood_movies_count} · South ${r.south_movies_count} · Bollywood ${r.bollywood_movies_count}`;
    }

    (insightsPreview.genre_names || []).forEach((g) => {
      const opt = document.createElement("option");
      opt.value = g;
      opt.textContent = g;
      el.discoverGenre.appendChild(opt);
    });

    await runPrediction(state.selectedMovieId);
  } catch (err) {
    console.error("Initialization error:", err);
    showAlert(`Startup issue: ${err.message}`);
  }
}

// Navigation bindings
document.querySelectorAll("[data-open-tab]").forEach((btn) => {
  btn.addEventListener("click", () => showWorkspace(btn.dataset.openTab));
});

document.querySelectorAll("[data-genre]").forEach((btn) => {
  btn.addEventListener("click", () => {
    el.discoverIndustry.value = "All";
    el.discoverGenre.value = btn.dataset.genre;
    showWorkspace("discover");
  });
});

document.querySelectorAll(".ws-tab").forEach((btn) => {
  btn.addEventListener("click", () => switchTab(btn.dataset.tab));
});

el.backToHeroBtn.addEventListener("click", showHero);

// Search & Prediction events
el.modelSelect.addEventListener("change", () => runPrediction(state.selectedMovieId));

el.searchForm.addEventListener("submit", (e) => {
  e.preventDefault();
  handleSearch(el.searchInput.value.trim());
});

el.searchInput.addEventListener("input", () => {
  clearTimeout(state.autocompleteTimer);
  state.autocompleteTimer = setTimeout(() => {
    renderAutocomplete(el.searchInput.value, el.liveAutocomplete, async (movieId) => {
      el.liveAutocomplete.classList.add("is-hidden");
      el.searchMatches.classList.add("is-hidden");
      await runPrediction(movieId);
    });
  }, 200);
});

document.addEventListener("click", (e) => {
  if (!e.target.closest(".search-input-wrap")) {
    el.liveAutocomplete.classList.add("is-hidden");
  }
});

document.querySelectorAll("[data-quick-id]").forEach((btn) => {
  btn.addEventListener("click", () => {
    el.searchMatches.classList.add("is-hidden");
    el.liveAutocomplete.classList.add("is-hidden");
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

el.predictionResult.addEventListener("click", (e) => {
  const simBtn = e.target.closest("[data-jump-movie]");
  if (!simBtn) return;
  runPrediction(Number(simBtn.dataset.jumpMovie));
  window.scrollTo({ top: 0, behavior: "smooth" });
});

el.discoverGrid.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-inspect-movie]");
  if (!btn) return;
  switchTab("predictor");
  runPrediction(Number(btn.dataset.inspectMovie));
});

[el.discoverIndustry, el.discoverGenre, el.discoverEra, el.discoverMinRatings, el.discoverSort].forEach((sel) => {
  sel.addEventListener("change", loadDiscover);
});

// Spotlight search on Hero
function openSpotlight() {
  if (typeof el.spotlightModal.showModal === "function") {
    el.spotlightModal.showModal();
    el.spotlightInput.value = "";
    renderAutocomplete("Oppenheimer", el.spotlightResults, async (movieId) => {
      el.spotlightModal.close();
      showWorkspace("predictor");
      await runPrediction(movieId);
    });
    setTimeout(() => el.spotlightInput.focus(), 40);
  } else {
    showWorkspace("predictor");
  }
}

el.heroSearchBtn.addEventListener("click", openSpotlight);
el.spotlightCloseBtn.addEventListener("click", () => el.spotlightModal.close());
el.spotlightInput.addEventListener("input", () => {
  clearTimeout(state.spotlightTimer);
  state.spotlightTimer = setTimeout(() => {
    renderAutocomplete(el.spotlightInput.value || "Oppenheimer", el.spotlightResults, async (movieId) => {
      el.spotlightModal.close();
      showWorkspace("predictor");
      await runPrediction(movieId);
    });
  }, 180);
});

window.addEventListener("keydown", (e) => {
  if (document.body.classList.contains("mode-hero") && !el.spotlightModal.open) {
    if (e.key === "/" || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k")) {
      e.preventDefault();
      openSpotlight();
    }
  }
});

bootstrap();
