from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = PROJECT_ROOT / "src" / "frontend" / "web" / "assets"
ARTIFACT_DIR = Path(
    r"C:\Users\Divyansh Chaudhary\.gemini\antigravity\brain\3b92b980-af76-4f25-813d-914ed0581b20"
)

SHEET_W = 2336
SHEET_H = 1744
CELL_W = 380
CELL_H = 570
COL_XS = [8 + c * (CELL_W + 8) for c in range(6)]
ROW_YS = [8 + r * (CELL_H + 9) for r in range(3)]

FONT_SERIF_BOLD = Path(r"C:\Windows\Fonts\BOD_B.TTF")
FONT_SERIF_REG = Path(r"C:\Windows\Fonts\BASKVILL.TTF")
FONT_SANS = Path(r"C:\Windows\Fonts\bahnschrift.ttf")
FONT_FALLBACK = Path(r"C:\Windows\Fonts\arialbd.ttf")

# 36 curated MovieLens titles paired with the 4 generated 3x3 artwork grids
# (18 on Sheet A: indices 0..17, 18 on Sheet B: indices 18..35)
POSTERS = [
    # --- Sheet A (grid_a1 + grid_a2) ---
    {"index": 0, "sheet": "A", "grid": "a1", "cell": (0, 0), "movie_id": 318, "title": "THE SHAWSHANK\nREDEMPTION", "year": "1994", "sub": "CRIME · DRAMA", "spine": "#224359", "style": "bottom_serif", "accent": "#e7d2a8"},
    {"index": 1, "sheet": "A", "grid": "a1", "cell": (1, 0), "movie_id": 2571, "title": "THE MATRIX", "year": "1999", "sub": "SCI-FI · ACTION", "spine": "#113b26", "style": "center_sans", "accent": "#7df5a8"},
    {"index": 2, "sheet": "A", "grid": "a1", "cell": (2, 0), "movie_id": 296, "title": "PULP\nFICTION", "year": "1994", "sub": "CRIME · THRILLER", "spine": "#b82622", "style": "top_bold", "accent": "#f6cc4e"},
    {"index": 3, "sheet": "A", "grid": "a1", "cell": (0, 1), "movie_id": 79132, "title": "INCEPTION", "year": "2010", "sub": "SCI-FI · MYSTERY", "spine": "#2e4d66", "style": "top_serif", "accent": "#f5efe6"},
    {"index": 4, "sheet": "A", "grid": "a1", "cell": (1, 1), "movie_id": 109487, "title": "INTERSTELLAR", "year": "2014", "sub": "SCI-FI · IMAX", "spine": "#1a2538", "style": "top_sans", "accent": "#f5cc8c"},
    {"index": 5, "sheet": "A", "grid": "a1", "cell": (2, 1), "movie_id": 5618, "title": "SPIRITED\nAWAY", "year": "2001", "sub": "ANIMATION · FANTASY", "spine": "#a63a2b", "style": "top_serif", "accent": "#fbe8c6"},
    {"index": 6, "sheet": "A", "grid": "a1", "cell": (0, 2), "movie_id": 858, "title": "THE\nGODFATHER", "year": "1972", "sub": "CRIME · DRAMA", "spine": "#1c1412", "style": "top_serif", "accent": "#f2ece4"},
    {"index": 7, "sheet": "A", "grid": "a1", "cell": (1, 2), "movie_id": 2959, "title": "FIGHT CLUB", "year": "1999", "sub": "DRAMA · THRILLER", "spine": "#c73e6a", "style": "bottom_sans", "accent": "#ff8ec7"},
    {"index": 8, "sheet": "A", "grid": "a1", "cell": (2, 2), "movie_id": 58559, "title": "THE DARK\nKNIGHT", "year": "2008", "sub": "ACTION · CRIME", "spine": "#1f3347", "style": "bottom_sans", "accent": "#f7a440"},
    {"index": 9, "sheet": "A", "grid": "a2", "cell": (0, 0), "movie_id": 1, "title": "TOY STORY", "year": "1995", "sub": "ANIMATION · COMEDY", "spine": "#2c78bf", "style": "top_bold", "accent": "#ffe054"},
    {"index": 10, "sheet": "A", "grid": "a2", "cell": (1, 0), "movie_id": 541, "title": "BLADE\nRUNNER", "year": "1982", "sub": "SCI-FI · NOIR", "spine": "#293452", "style": "top_sans", "accent": "#76f1ff"},
    {"index": 11, "sheet": "A", "grid": "a2", "cell": (2, 0), "movie_id": 356, "title": "FORREST\nGUMP", "year": "1994", "sub": "DRAMA · ROMANCE", "spine": "#c9b997", "style": "top_serif", "accent": "#fff8ec"},
    {"index": 12, "sheet": "A", "grid": "a2", "cell": (0, 1), "movie_id": 260, "title": "STAR WARS\nA NEW HOPE", "year": "1977", "sub": "ADVENTURE · SCI-FI", "spine": "#b5632a", "style": "bottom_sans", "accent": "#ffe3a8"},
    {"index": 13, "sheet": "A", "grid": "a2", "cell": (1, 1), "movie_id": 480, "title": "JURASSIC\nPARK", "year": "1993", "sub": "ADVENTURE · SCI-FI", "spine": "#a8241c", "style": "bottom_bold", "accent": "#f6c959"},
    {"index": 14, "sheet": "A", "grid": "a2", "cell": (2, 1), "movie_id": 1214, "title": "ALIEN", "year": "1979", "sub": "HORROR · SCI-FI", "spine": "#13261d", "style": "top_sans", "accent": "#9bf7b6"},
    {"index": 15, "sheet": "A", "grid": "a2", "cell": (0, 2), "movie_id": 47, "title": "SE7EN", "year": "1995", "sub": "MYSTERY · THRILLER", "spine": "#40362a", "style": "bottom_sans", "accent": "#e5d5bc"},
    {"index": 16, "sheet": "A", "grid": "a2", "cell": (1, 2), "movie_id": 924, "title": "2001: A SPACE\nODYSSEY", "year": "1968", "sub": "SCI-FI · CLASSIC", "spine": "#12141f", "style": "top_sans", "accent": "#f2efe9"},
    {"index": 17, "sheet": "A", "grid": "a2", "cell": (2, 2), "movie_id": 7361, "title": "ETERNAL\nSUNSHINE", "year": "2004", "sub": "DRAMA · ROMANCE", "spine": "#315c7a", "style": "top_serif", "accent": "#101b28"},
    # --- Sheet B (grid_b1 + grid_b2) ---
    {"index": 18, "sheet": "B", "grid": "b1", "cell": (0, 0), "movie_id": 4993, "title": "THE LORD OF\nTHE RINGS", "year": "2001", "sub": "ADVENTURE · FANTASY", "spine": "#24422a", "style": "bottom_serif", "accent": "#f3d88b"},
    {"index": 19, "sheet": "B", "grid": "b1", "cell": (1, 0), "movie_id": 109374, "title": "THE GRAND\nBUDAPEST HOTEL", "year": "2014", "sub": "COMEDY · DRAMA", "spine": "#cf7c90", "style": "bottom_serif", "accent": "#fff8f6"},
    {"index": 20, "sheet": "B", "grid": "b1", "cell": (2, 0), "movie_id": 593, "title": "SILENCE OF\nTHE LAMBS", "year": "1991", "sub": "CRIME · THRILLER", "spine": "#e0dbd0", "style": "bottom_serif", "accent": "#1c1816"},
    {"index": 21, "sheet": "B", "grid": "b1", "cell": (0, 1), "movie_id": 912, "title": "CASABLANCA", "year": "1942", "sub": "DRAMA · ROMANCE", "spine": "#3a3632", "style": "top_serif", "accent": "#f6f2ea"},
    {"index": 22, "sheet": "B", "grid": "b1", "cell": (1, 1), "movie_id": 1213, "title": "GOODFELLAS", "year": "1990", "sub": "CRIME · DRAMA", "spine": "#6b1815", "style": "top_bold", "accent": "#f8f4ed"},
    {"index": 23, "sheet": "B", "grid": "b1", "cell": (2, 1), "movie_id": 527, "title": "SCHINDLER'S\nLIST", "year": "1993", "sub": "DRAMA · WAR", "spine": "#2b2b2b", "style": "top_serif", "accent": "#f2ece9"},
    {"index": 24, "sheet": "B", "grid": "b1", "cell": (0, 2), "movie_id": 4973, "title": "AMÉLIE", "year": "2001", "sub": "COMEDY · ROMANCE", "spine": "#215e3e", "style": "top_serif", "accent": "#ffdf9a"},
    {"index": 25, "sheet": "B", "grid": "b1", "cell": (1, 2), "movie_id": 903, "title": "VERTIGO", "year": "1958", "sub": "MYSTERY · THRILLER", "spine": "#c94d29", "style": "top_bold", "accent": "#111010"},
    {"index": 26, "sheet": "B", "grid": "b1", "cell": (2, 2), "movie_id": 112552, "title": "WHIPLASH", "year": "2014", "sub": "DRAMA · MUSIC", "spine": "#997324", "style": "bottom_sans", "accent": "#f7cb66"},
    {"index": 27, "sheet": "B", "grid": "b2", "cell": (0, 0), "movie_id": 122882, "title": "MAD MAX:\nFURY ROAD", "year": "2015", "sub": "ACTION · SCI-FI", "spine": "#b84a16", "style": "top_bold", "accent": "#fff1d0"},
    {"index": 28, "sheet": "B", "grid": "b2", "cell": (1, 0), "movie_id": 164179, "title": "ARRIVAL", "year": "2016", "sub": "SCI-FI · MYSTERY", "spine": "#5e6b73", "style": "bottom_sans", "accent": "#eef3f5"},
    {"index": 29, "sheet": "B", "grid": "b2", "cell": (2, 0), "movie_id": 106920, "title": "HER", "year": "2013", "sub": "DRAMA · ROMANCE", "spine": "#cf4836", "style": "bottom_serif", "accent": "#fff4ef"},
    {"index": 30, "sheet": "B", "grid": "bolly", "cell": (0, 0), "movie_id": 73881, "title": "3 IDIOTS", "year": "2009", "sub": "BOLLYWOOD · DRAMA", "spine": "#c87a3b", "style": "top_bold", "accent": "#fff4dc"},
    {"index": 31, "sheet": "B", "grid": "bolly", "cell": (1, 0), "movie_id": 200001, "title": "DANGAL", "year": "2016", "sub": "BOLLYWOOD · SPORTS", "spine": "#9e5e22", "style": "bottom_bold", "accent": "#ffe29c"},
    {"index": 32, "sheet": "B", "grid": "bolly", "cell": (2, 0), "movie_id": 200002, "title": "DILWALE DULHANIA\nLE JAYENGE", "year": "1995", "sub": "BOLLYWOOD · ROMANCE", "spine": "#d4a62a", "style": "top_serif", "accent": "#ffffff"},
    {"index": 33, "sheet": "B", "grid": "bolly", "cell": (0, 1), "movie_id": 200003, "title": "SHOLAY", "year": "1975", "sub": "BOLLYWOOD · CLASSIC", "spine": "#a62a16", "style": "top_bold", "accent": "#ffe3b0"},
    {"index": 34, "sheet": "B", "grid": "bolly", "cell": (1, 1), "movie_id": 200005, "title": "ANDHADHUN", "year": "2018", "sub": "BOLLYWOOD · THRILLER", "spine": "#183329", "style": "top_sans", "accent": "#f3d888"},
    {"index": 35, "sheet": "B", "grid": "bolly", "cell": (2, 1), "movie_id": 200004, "title": "ZINDAGI NA\nMILEGI DOBARA", "year": "2011", "sub": "BOLLYWOOD · DRAMA", "spine": "#b36130", "style": "top_serif", "accent": "#fff5e4"},
]

# Exact Folio front-to-back 32-item display order blending Hollywood, World Cinema, and Bollywood icons
DISPLAY_ORDER = [
    0, 22, 30, 5, 9, 31, 13, 2, 34, 19, 11, 7, 32, 15, 24, 4,
    35, 28, 17, 21, 1, 33, 14, 8, 25, 3, 18, 10, 29, 16, 23, 6,
]


def _load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    target = path if path.exists() else FONT_FALLBACK
    return ImageFont.truetype(str(target), size=size)


def _find_grid_file(prefix: str) -> Path:
    pattern = "bollywood_minimalist_poster_grid*" if prefix == "bolly" else f"grid_{prefix}*"
    local = sorted(ASSETS_DIR.glob(f"{pattern}.jpg")) + sorted(ASSETS_DIR.glob(f"{pattern}.png"))
    if local:
        return local[-1]
    art = sorted(ARTIFACT_DIR.glob(f"{pattern}.jpg")) + sorted(ARTIFACT_DIR.glob(f"{pattern}.png"))
    if art:
        return art[-1]
    raise FileNotFoundError(f"Could not find generated artwork grid for '{prefix}'.")


def _crop_panel(grid_img: Image.Image, col: int, row: int, rows: int = 3) -> Image.Image:
    gw, gh = grid_img.size
    pw = gw / 3.0
    ph = gh / float(rows)
    # Trim 4% inset from every edge of the 3x3 cell so grid borders never bleed in.
    inset_x = pw * 0.045
    inset_y = ph * 0.045
    box = (
        int(round(col * pw + inset_x)),
        int(round(row * ph + inset_y)),
        int(round((col + 1) * pw - inset_x)),
        int(round((row + 1) * ph - inset_y)),
    )
    panel = grid_img.crop(box).convert("RGB")

    # Center-crop/resize to 2:3 (CELL_W x CELL_H) cleanly using LANCZOS
    target_ratio = CELL_W / CELL_H
    cur_w, cur_h = panel.size
    cur_ratio = cur_w / cur_h
    if cur_ratio > target_ratio:
        new_w = int(round(cur_h * target_ratio))
        left = (cur_w - new_w) // 2
        panel = panel.crop((left, 0, left + new_w, cur_h))
    else:
        new_h = int(round(cur_w / target_ratio))
        top = (cur_h - new_h) // 2
        panel = panel.crop((0, top, cur_w, top + new_h))

    panel = panel.resize((CELL_W, CELL_H), Image.Resampling.LANCZOS)
    return ImageEnhance.Contrast(panel).enhance(1.08)


def _apply_poster_typography(panel: Image.Image, spec: dict) -> Image.Image:
    canvas = panel.convert("RGBA")
    overlay = Image.new("RGBA", (CELL_W, CELL_H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)

    accent = spec["accent"]
    is_light_text = accent.lower() not in {"#101b28", "#1c1816", "#111010"}
    scrim_rgb = (6, 7, 10) if is_light_text else (246, 242, 232)

    style = spec["style"]
    at_top = style.startswith("top") or style.startswith("center")

    # Subtle directional gradient band behind typography AND opposite edge kicker
    for y in range(72):
        alpha = int(145 * (1.0 - y / 72.0) ** 1.35)
        odraw.line([(0, y), (CELL_W, y)], fill=(6, 7, 10, alpha))
    for dy in range(72):
        y = CELL_H - 1 - dy
        alpha = int(155 * (1.0 - dy / 72.0) ** 1.35)
        odraw.line([(0, y), (CELL_W, y)], fill=(6, 7, 10, alpha))

    if style.startswith("top"):
        for y in range(210):
            alpha = int(170 * (1.0 - y / 210.0) ** 1.35)
            odraw.line([(0, y), (CELL_W, y)], fill=(*scrim_rgb, alpha))
    elif style.startswith("bottom"):
        for dy in range(220):
            y = CELL_H - 1 - dy
            alpha = int(185 * (1.0 - dy / 220.0) ** 1.3)
            odraw.line([(0, y), (CELL_W, y)], fill=(*scrim_rgb, alpha))
    else:
        for y in range(CELL_H):
            dist = abs(y - CELL_H * 0.45) / (CELL_H * 0.45)
            alpha = int(130 * max(0.0, 1.0 - dist) ** 1.6)
            odraw.line([(0, y), (CELL_W, y)], fill=(*scrim_rgb, alpha))

    # Crisp thin editorial inner hairline
    border_col = (255, 255, 255, 42) if is_light_text else (15, 15, 15, 48)
    odraw.rectangle([10, 10, CELL_W - 11, CELL_H - 11], outline=border_col, width=1)

    canvas = Image.alpha_composite(canvas, overlay)
    draw = ImageDraw.Draw(canvas)

    title_lines = spec["title"].split("\n")
    max_len = max(len(line) for line in title_lines)
    if "serif" in style:
        base_size = 42 if max_len <= 10 else (34 if max_len <= 14 else 29)
        title_font = _load_font(FONT_SERIF_BOLD, base_size)
    elif "bold" in style:
        base_size = 46 if max_len <= 9 else (36 if max_len <= 13 else 30)
        title_font = _load_font(FONT_FALLBACK, base_size)
    else:
        base_size = 42 if max_len <= 10 else (34 if max_len <= 14 else 28)
        title_font = _load_font(FONT_SANS, base_size)

    meta_font = _load_font(FONT_SANS, 12)
    year_font = _load_font(FONT_SERIF_REG, 13)

    # Compute title block height
    line_heights = []
    for line in title_lines:
        bbox = draw.textbbox((0, 0), line, font=title_font)
        line_heights.append(bbox[3] - bbox[1])
    total_th = sum(line_heights) + max(0, len(title_lines) - 1) * 8

    if style.startswith("top"):
        y_cursor = 34
        footer_y = CELL_H - 36
    elif style.startswith("bottom"):
        y_cursor = CELL_H - 58 - total_th
        footer_y = 26
    else:
        y_cursor = int((CELL_H - total_th) * 0.44)
        footer_y = CELL_H - 36

    # Top/opposite small editorial stamp (year + genre)
    kicker_text = f"{spec['year']}   ·   {spec['sub']}"
    kbox = draw.textbbox((0, 0), kicker_text, font=meta_font)
    kx = (CELL_W - (kbox[2] - kbox[0])) // 2
    kicker_fill = accent if is_light_text else "#f4efe4"
    draw.text((kx + 1, footer_y + 1), kicker_text, font=meta_font, fill=(0, 0, 0, 175))
    draw.text((kx, footer_y), kicker_text, font=meta_font, fill=kicker_fill)

    # Render title lines centered with clean contrast
    shadow_col = (0, 0, 0, 165) if is_light_text else (255, 255, 255, 110)
    for line, lh in zip(title_lines, line_heights):
        bbox = draw.textbbox((0, 0), line, font=title_font)
        lw = bbox[2] - bbox[0]
        tx = (CELL_W - lw) // 2
        draw.text((tx + 1, y_cursor + 2), line, font=title_font, fill=shadow_col)
        draw.text((tx, y_cursor), line, font=title_font, fill=accent)
        y_cursor += lh + 8

    # Tiny Criterion/CineRate collection mark
    edition = "CINERATE EDITION"
    ebox = draw.textbbox((0, 0), edition, font=year_font)
    ex = (CELL_W - (ebox[2] - ebox[0])) // 2
    ey = (y_cursor + 6) if style.startswith("top") else (CELL_H - 32 if style.startswith("bottom") else y_cursor + 10)
    if style.startswith("bottom"):
        ey = CELL_H - 32
    ed_fill = (*Image.new("RGB", (1, 1), kicker_fill).getpixel((0, 0)), 210)
    draw.text((ex + 1, ey + 1), edition, font=year_font, fill=(0, 0, 0, 160))
    draw.text((ex, ey), edition, font=year_font, fill=ed_fill)

    return canvas.convert("RGB")


def build_sheets() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    grids = {key: Image.open(_find_grid_file(key)) for key in ("a1", "a2", "b1", "b2", "bolly")}

    sheet_a = Image.new("RGB", (SHEET_W, SHEET_H), (0, 0, 0))
    sheet_b = Image.new("RGB", (SHEET_W, SHEET_H), (0, 0, 0))

    manifest_posters = []
    for item in POSTERS:
        idx = item["index"]
        local_idx = idx if item["sheet"] == "A" else (idx - 18)
        grid_col, grid_row = item["cell"]
        grid_rows = 2 if item["grid"] == "bolly" else 3
        panel = _crop_panel(grids[item["grid"]], grid_col, grid_row, rows=grid_rows)
        poster = _apply_poster_typography(panel, item)

        sheet_col = local_idx % 6
        sheet_row = local_idx // 6
        x = COL_XS[sheet_col]
        y = ROW_YS[sheet_row]
        target_sheet = sheet_a if item["sheet"] == "A" else sheet_b
        target_sheet.paste(poster, (x, y))

        manifest_posters.append({
            "index": idx,
            "sheet": item["sheet"],
            "box": [x, y, CELL_W, CELL_H],
            "spine_color": item["spine"],
            "movie_id": item["movie_id"],
            "title_short": item["title"].replace("\n", " "),
            "year": int(item["year"]),
        })

    sheet_a_path = ASSETS_DIR / "posters_sheet_a.webp"
    sheet_b_path = ASSETS_DIR / "posters_sheet_b.webp"
    sheet_a.save(sheet_a_path, format="WEBP", quality=92, method=6)
    sheet_b.save(sheet_b_path, format="WEBP", quality=92, method=6)

    manifest = {
        "sheet_width": SHEET_W,
        "sheet_height": SHEET_H,
        "order": DISPLAY_ORDER,
        "posters": manifest_posters,
    }
    manifest_path = ASSETS_DIR / "posters_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {sheet_a_path} ({sheet_a_path.stat().st_size:,} bytes)")
    print(f"Wrote {sheet_b_path} ({sheet_b_path.stat().st_size:,} bytes)")
    print(f"Wrote {manifest_path} with {len(manifest_posters)} posters and {len(DISPLAY_ORDER)} showcase slots.")


if __name__ == "__main__":
    build_sheets()
