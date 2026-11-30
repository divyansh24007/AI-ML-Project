# CineRate — Frontend Architecture & Design System

> Grounded directly in `src/frontend/web/` and aligned with the Folio 3D Hero specification and CineRate PRD Section 10.

---

## 1. Visual Identity & Design System

- **Stage 1 — 3D Showcase Hero (`#hero-stage`):**
  - **Background:** `#000000` pure black (`overflow: hidden` locked `100vh` viewport).
  - **Typography:** Google Fonts `Libre Caslon Display` (400) for wordmark & brand name; `Inter` (400, 500, 600, 700) for navigation, link row, and UI.
  - **Brand Emblem:** `#b8a58a` warm parchment rounded tile (`2.1vw × 2.4vw`) with `#16120d` vertical spine bar.
  - **Primary CTA Pill:** `#ffffff` fill with `#000000` ink (`border-radius: 0.4vw`).
- **Stage 2 — CineRate Studio Workspace (`#workspace-stage`):**
  - **Dark-Cinema Tokens (`styles.css`):**
    - `--bg-app: #101216`, `--surface: #1a1f27`, `--surface-elevated: #232a35`
    - `--text-primary: #f4f6f8`, `--text-secondary: #b7c0cc`
    - `--accent: #e3b341`, `--positive: #4dba83`, `--warning: #f0a44b`, `--error: #e36a6a`

---

## 2. File & Asset Inventory (`src/frontend/`)

| File | Responsibility |
|---|---|
| `src/frontend/web/index.html` | Import map (`three@0.160.0` + `three/addons/`), Google Fonts, Stage 1 3D Hero DOM, Stage 2 CineRate Studio tabs, Profile Switcher `<dialog>`. |
| `src/frontend/web/styles.css` | Exact Folio hero `vw`/`vh` layout, responsive `<=760px` rules, dark-cinema tokens, accessible focus rings, bar charts, poster crop rules. |
| `src/frontend/web/hero.js` | Three.js r160 WebGLRenderer (`ACESFilmicToneMapping` exposure `1.05`, `RoomEnvironment` PMREM), 32 `BoxGeometry(1, 1.5, 0.2)` cases, 3px gutter trim UV slicing, `K=70 / C=12.5` 4-sub-step spring physics, WAAPI intro choreography, pointer wave + 4s idle/touch sweep, raycasted hover HUD & click-to-predict. |
| `src/frontend/web/app.js` | API client (`fetch`), HTML-escaped UI rendering (`esc()`), search/predictor view, SVD `For You` filters, `Insights` charts + `<details>` accessible data tables, `Evaluation` split tables + chart gallery. |
| `src/frontend/web/assets/posters_sheet_a.webp` & `posters_sheet_b.webp` | Local `2336 × 1744` 6×3 sprite sheets containing 36 bespoke illustrated Criterion-style movie posters for MovieLens titles. |
| `src/frontend/web/assets/posters_manifest.json` | Maps each slot (`0..31`) in front-to-back display order to sheet (`A`/`B`), `(x, y, w, h)` box, spine hex colour, and `movie_id`. |
| `src/frontend/streamlit_app.py` | Optional Streamlit compatibility interface using the same `src/db` and `src/services` modules (`width="stretch"`). |

---

## 3. 3D Wave & Spring Physics Details

1. **Sprite UV Mapping:** Each cover clones its sheet texture (`SRGBColorSpace`, max `anisotropy`) and crops 3px per side:
   - `repeat = ((w - 6) / 2336, (h - 6) / 1744)`
   - `offset = ((x + 3) / 2336, 1 - (y + h - 3) / 1744)`
2. **Row Geometry:** Case `i` (`0..31`, front-to-back) sits in a group at `(1.55 + i * -0.5, -1.12, 0.9 + i * -0.2)` with `rotation.y = 0.32`.
3. **Spring Integration:** Each frame runs 4 sub-steps (`dt <= 0.05s`) updating both vertical lift (`0.78 * influence`) and forward z protrusion (`lift * 0.35`) with `K = 70`, `C = 12.5`, plus slight pitch `mesh.rotation.x = -v * 0.012`.
4. **Pointer & Accessibility:** Coarse-pointer devices or 4s pointer inactivity drive a sinusoidal virtual sweep between case 29 and case 1; `prefers-reduced-motion` disables animated wave motion cleanly while keeping all 32 posters visible and clickable.
