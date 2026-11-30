# CineRate — Frontend Architecture & Design System

> Grounded directly in `src/frontend/web/` and aligned with the Folio 3D Hero specification and CineRate PRD.

---

## 1. Visual Identity & Design System

- **Stage 1 — 3D Showcase Hero (`#hero-stage`):**
  - **Background:** `#000000` pure black (`overflow: hidden` locked `100vh` viewport).
  - **Typography:** Google Fonts `Libre Caslon Display` (400) for wordmark & brand name; `Inter` (400, 500, 600, 700) for navigation, link row, and Studio UI.
  - **Brand Emblem:** `#b8a58a` warm parchment rounded tile (`2.1vw × 2.4vw`) with `#16120d` vertical spine bar.
  - **Hero Navigation & Genre Links:** Clean universal top bar (`Predictor`, `Discover`, `Insights`, `Models`, `Search /`, `Open Predictor`) and 8 category links (`All Movies`, `Action`, `Sci-Fi`, `Drama`, `Thriller`, `Crime`, `Animation`, `Methodology`).
  - **Spotlight Quick Search (`/` or `Ctrl+K`):** Overlay instant search across New Hollywood, South Indian, Bollywood, and World Cinema titles, tags, IDs, and `tt...` IMDb IDs.
- **Stage 2 — CineRate Studio Workspace (`#workspace-stage`):**
  - **Dark-Cinema Tokens (`styles.css`):**
    - `--bg-app: #0d1015`, `--surface: #161b23`, `--surface-elevated: #1f2631`
    - `--accent: #e3b341`, `--hollywood: #6cb8ff`, `--south: #53d1b6`, `--bollywood: #f29d49`

---

## 2. File & Asset Inventory (`src/frontend/`)

| File | Responsibility |
|---|---|
| `src/frontend/web/index.html` | Import map pointing to local vendored Three.js r160, Google Fonts, Stage 1 3D Hero DOM + Spotlight modal, Stage 2 Studio tabs (`Movie Predictor`, `Discover & Rank`, `Data & Insights`, `Model Evaluation`, `About & Scope`). |
| `src/frontend/web/vendor/three/` | Local vendored Three.js r160 (`three.module.js` + `addons/environments/RoomEnvironment.js`) for reliable offline WebGL rendering. |
| `src/frontend/web/styles.css` | Editorial Folio-style `vw`/`vh` hero layout, responsive `<=760px` rules, industry badges (`--hollywood`, `--south`, `--bollywood`), verdict card & star-meter bars, discover cards, and diagnostic charts. |
| `src/frontend/web/hero.js` | Three.js r160 WebGLRenderer (`ACESFilmicToneMapping` exposure `1.05`, `RoomEnvironment` PMREM), 32 `BoxGeometry(1, 1.5, 0.2)` cases, 3px gutter trim UV slicing, `K=70 / C=12.5` 4-sub-step spring physics, pointer wave + 3.5s idle sweep, hover HUD (`Industry`, `ML Consensus`, `Dataset Avg`), and click-to-predict routing. |
| `src/frontend/web/app.js` | API client (`fetch`), HTML-escaped UI rendering (`esc()`), live debounced Predictor search with Hollywood / South Indian / Bollywood quick picks, verdict card + 5-model breakdown + SVD Similar Movies cards, Discover & Rank filters, Data & Insights (`New Hollywood`, `South Indian`, `Bollywood` highlights), and Evaluation charts/tables. |
| `src/frontend/web/assets/posters_sheet_a.webp` & `posters_sheet_b.webp` | Local `2336 × 1744` 6×3 sprite sheets containing 36 bespoke illustrated posters mapped by `posters_manifest.json`. |
| `src/frontend/streamlit_app.py` | Optional Streamlit compatibility interface backed by `predict_movie` and `discover_movies`. |
