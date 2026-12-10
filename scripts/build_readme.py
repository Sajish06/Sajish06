#!/usr/bin/env python3
"""
Builds a seamless dark-themed README.md component from profile-data.json
using pixel-aligned SVG slices so every project card and open-source row
is directly clickable on GitHub.

Zero external dependencies (Python 3.10+ standard library only).
"""

from __future__ import annotations

import hashlib
import html
import json
import math
import random
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "profile-data.json"
README_PATH = ROOT / "README.md"
ASSETS_DIR = ROOT / "assets"
SLICES_DIR = ASSETS_DIR / "slices"

FONT_STACK = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def truncate(text: str, max_len: int) -> str:
    text = text.strip()
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rstrip() + "…"


def text_w(text: str, char_w: float = 6.8) -> float:
    return round(len(text) * char_w, 1)


def generate_particle_torus(cx: float, cy: float) -> tuple[str, str]:
    rng = random.Random(42)
    palette = (
        ("#7C3AED", 0.34),
        ("#6366F1", 0.28),
        ("#A855F7", 0.16),
        ("#38BDF8", 0.10),
        ("#34D399", 0.05),
        ("#F8FAFC", 0.07),
    )

    def pick_color() -> str:
        r = rng.random()
        acc = 0.0
        for color, weight in palette:
            acc += weight
            if r <= acc:
                return color
        return "#6366F1"

    layers: list[list[str]] = [[], [], []]
    total_dots = 3800
    r_mid = 148.0

    for i in range(total_dots):
        angle = rng.uniform(0.0, 2.0 * math.pi)
        spread = rng.gauss(0.0, 35.0)
        radius = r_mid + spread
        if radius < 52.0 or radius > 266.0:
            continue

        x = radius * math.cos(angle)
        y = radius * math.sin(angle)

        dist_from_peak = abs(radius - r_mid)
        density_falloff = max(0.15, 1.0 - (dist_from_peak / 120.0))
        color = pick_color()

        if color == "#F8FAFC":
            dot_r = rng.uniform(0.65, 1.2)
            opacity = rng.uniform(0.7, 1.0) * density_falloff
        else:
            dot_r = rng.uniform(0.65, 1.5)
            opacity = rng.uniform(0.5, 1.0) * density_falloff

        layers[i % 3].append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{dot_r:.2f}" '
            f'fill="{color}" fill-opacity="{opacity:.2f}" />'
        )

    defs = """    <radialGradient id="torus-aura" cx="50%" cy="50%" r="50%">
      <stop offset="16%" stop-color="#0D1117" stop-opacity="0" />
      <stop offset="44%" stop-color="#7C3AED" stop-opacity="0.30" />
      <stop offset="60%" stop-color="#38BDF8" stop-opacity="0.16" />
      <stop offset="80%" stop-color="#6366F1" stop-opacity="0.06" />
      <stop offset="100%" stop-color="#0D1117" stop-opacity="0" />
    </radialGradient>"""

    body = f"""  <g transform="translate({cx:.1f}, {cy:.1f})">
    <circle cx="0" cy="0" r="255" fill="url(#torus-aura)" />
    <g class="ring-layer-1">
      {"".join(layers[0])}
    </g>
    <g class="ring-layer-2">
      {"".join(layers[1])}
    </g>
    <g class="ring-layer-3">
      {"".join(layers[2])}
    </g>
  </g>"""

    return defs, body


def render_section_label(label: str, x: float, y: float) -> str:
    return (
        f'  <text x="{x}" y="{y}" font-family="{FONT_STACK}" font-size="10.5" '
        f'font-weight="600" letter-spacing="1.4" fill="#8B949E">{esc(label)}</text>'
    )


def render_card(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    description: str,
    tech: str | None = None,
    role: str | None = None,
    accent: str = "#6366F1",
) -> str:
    title_t = truncate(title, 32)
    desc_t = truncate(description, 52)

    pills: list[str] = []
    px = x + 16.0
    if tech:
        tech_w = max(44.0, text_w(tech, 6.4) + 16.0)
        pills.extend(
            [
                f'  <rect x="{px:.1f}" y="{y + 56:.1f}" width="{tech_w:.1f}" height="20" rx="5" fill="#161B22" fill-opacity="0.9" stroke="#30363D" />',
                f'  <text x="{px + tech_w / 2:.1f}" y="{y + 69.5:.1f}" text-anchor="middle" font-family="{MONO_STACK}" font-size="10.5" fill="#38BDF8">{esc(tech)}</text>',
            ]
        )
        px += tech_w + 7.0

    if role:
        rw = max(48.0, text_w(role, 6.4) + 16.0)
        pills.extend(
            [
                f'  <rect x="{px:.1f}" y="{y + 56:.1f}" width="{rw:.1f}" height="20" rx="5" fill="#161B22" fill-opacity="0.9" stroke="#34D399" stroke-opacity="0.45" />',
                f'  <text x="{px + rw / 2:.1f}" y="{y + 69.5:.1f}" text-anchor="middle" font-family="{MONO_STACK}" font-size="10.5" fill="#34D399">{esc(role)}</text>',
            ]
        )

    pills_svg = "\n".join(pills)
    pills_block = f"\n{pills_svg}" if pills_svg else ""

    return f"""  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" fill="#0D1117" fill-opacity="0.68" stroke="#30363D" stroke-opacity="0.90" />
  <circle cx="{x + 19:.1f}" cy="{y + 22:.1f}" r="3" fill="{accent}" />
  <text x="{x + 29:.1f}" y="{y + 26.5:.1f}" font-family="{FONT_STACK}" font-size="14" font-weight="600" fill="#F0F6FC">{esc(title_t)}</text>
  <text x="{x + w - 16:.1f}" y="{y + 26.5:.1f}" text-anchor="end" font-family="{FONT_STACK}" font-size="12.5" fill="#8B949E">↗</text>
  <text x="{x + 16:.1f}" y="{y + 45.5:.1f}" font-family="{FONT_STACK}" font-size="11.8" fill="#8B949E">{esc(desc_t)}</text>{pills_block}"""


def wrap_slice(
    sx: float,
    sy: float,
    sw: float,
    sh: float,
    master_w: float,
    master_h: float,
    torus_defs: str,
    backdrop_and_torus: str,
    foreground_elements: list[str],
    aria_label: str,
) -> str:
    fg = "\n".join(foreground_elements)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="{sx:.1f} {sy:.1f} {sw:.1f} {sh:.1f}" width="{sw:.0f}" height="{sh:.0f}" role="img" aria-label="{esc(aria_label)}">
  <defs>
    <clipPath id="card-clip">
      <rect x="0.5" y="0.5" width="{master_w - 1:.0f}" height="{master_h - 1:.0f}" rx="14" />
    </clipPath>
    <radialGradient id="top-corner-light" cx="0%" cy="0%" r="100%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.38" />
      <stop offset="32%" stop-color="#3B82F6" stop-opacity="0.18" />
      <stop offset="62%" stop-color="#6366F1" stop-opacity="0.06" />
      <stop offset="100%" stop-color="#0D1117" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="bottom-corner-light" cx="100%" cy="100%" r="100%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.38" />
      <stop offset="32%" stop-color="#3B82F6" stop-opacity="0.18" />
      <stop offset="62%" stop-color="#6366F1" stop-opacity="0.06" />
      <stop offset="100%" stop-color="#0D1117" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="corner-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.85" />
      <stop offset="20%" stop-color="#21262D" stop-opacity="1" />
      <stop offset="80%" stop-color="#21262D" stop-opacity="1" />
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0.85" />
    </linearGradient>
{torus_defs}
    <style>
      .ring-layer-1 {{ animation: spin-cw 52s linear infinite; }}
      .ring-layer-2 {{ animation: spin-ccw 38s linear infinite; }}
      .ring-layer-3 {{ animation: spin-cw 28s linear infinite, breathe 7s ease-in-out infinite; }}
      @keyframes spin-cw {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes spin-ccw {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      @keyframes breathe {{ 0%, 100% {{ opacity: 0.72; }} 50% {{ opacity: 1.0; }} }}
      @media (prefers-reduced-motion: reduce) {{
        .ring-layer-1, .ring-layer-2, .ring-layer-3 {{ animation: none; }}
      }}
    </style>
  </defs>
{backdrop_and_torus}
{fg}
</svg>
"""


def build_slices_and_readme(data: dict) -> list[str]:
    width = 860.0
    half_w = width / 2.0
    pad_x = 42.0
    content_w = width - 2 * pad_x
    col_gap = 16.0
    card_w = (content_w - col_gap) / 2.0
    default_card_h = 88.0
    row_gap = 14.0

    name = data.get("name", "Developer")
    tagline = data.get("tagline", "")
    personal = data.get("personal_projects", [])
    group = data.get("group_projects", [])
    oss = data.get("open_source", [])
    skills = data.get("skills", [])
    interests = data.get("interests", [])

    # 1. Compute exact vertical layout and slice definitions
    slice_specs: list[dict] = []
    all_elements: list[str] = []

    y = 44.0
    header_elems = [
        f'  <text x="{width / 2:.1f}" y="{y + 22:.1f}" text-anchor="middle" font-family="{FONT_STACK}" font-size="28" font-weight="700" letter-spacing="-0.5" fill="#F0F6FC">{esc(name)}</text>',
        f'  <text x="{width / 2:.1f}" y="{y + 45:.1f}" text-anchor="middle" font-family="{FONT_STACK}" font-size="13.5" fill="#8B949E">{esc(truncate(tagline, 78))}</text>',
    ]
    y += 74.0

    if personal:
        header_elems.append(render_section_label("PERSONAL PROJECTS", pad_x, y))
        y += 12.0
    slice_specs.append({"name": "00-header.svg", "x": 0.0, "y": 0.0, "w": width, "h": y, "w_pct": "100%", "url": None, "alt": f"{name} — {tagline}", "elems": header_elems})
    all_elements.extend(header_elems)

    def add_project_rows(items: list[dict], prefix: str, accent: str, next_label: str | None) -> None:
        nonlocal y
        has_pills = any(p.get("tech") or p.get("role") for p in items)
        card_h = default_card_h if has_pills else 64.0
        num_rows = (len(items) + 1) // 2
        for row in range(num_rows):
            slice_top = y
            is_last_row = row == num_rows - 1
            bottom_pad = 22.0 if is_last_row else row_gap
            slice_h = card_h + bottom_pad

            for col in range(2):
                idx = row * 2 + col
                sx = col * half_w
                if idx < len(items):
                    item = items[idx]
                    cx = pad_x + col * (card_w + col_gap)
                    card_svg = render_card(
                        cx, y, card_w, card_h,
                        item["title"], item["description"],
                        item.get("tech"),
                        role=item.get("role"),
                        accent=accent,
                    )
                    elems = [card_svg]
                    url = item.get("url")
                    alt = item["title"]
                else:
                    elems = []
                    url = None
                    alt = ""

                if is_last_row and col == 0 and next_label:
                    elems.append(render_section_label(next_label, pad_x, y + card_h + 28.0))
                slice_specs.append({
                    "name": f"{prefix}-{row}-{col}.svg",
                    "x": sx, "y": slice_top, "w": half_w, "h": slice_h,
                    "w_pct": "50%", "url": url, "alt": alt, "elems": elems,
                })
                all_elements.extend(elems)
            y += slice_h

    if personal:
        next_lbl = "GROUP PROJECTS" if group else ("OPEN SOURCE" if oss else None)
        if next_lbl:
            # Make room for next section label at the bottom of the last personal row
            pass
        # Actually, keep section labels in a clean full-width band so they never clip at half_w!
        # Let's adjust: put only cards in 50% slices, and section labels in full-width slices.
    slice_specs.clear()
    all_elements.clear()

    # Clean, exact pass: full-width header + label bands, 50% card bands, full-width OSS row bands, full-width bottom band.
    y = 44.0
    band_elems = [
        f'  <text x="{width / 2:.1f}" y="{y + 22:.1f}" text-anchor="middle" font-family="{FONT_STACK}" font-size="28" font-weight="700" letter-spacing="-0.5" fill="#F0F6FC">{esc(name)}</text>',
        f'  <text x="{width / 2:.1f}" y="{y + 45:.1f}" text-anchor="middle" font-family="{FONT_STACK}" font-size="13.5" fill="#8B949E">{esc(truncate(tagline, 78))}</text>',
    ]
    y += 74.0
    if personal:
        band_elems.append(render_section_label("PERSONAL PROJECTS", pad_x, y))
        y += 12.0
    slice_specs.append({"name": "00-header.svg", "x": 0.0, "y": 0.0, "w": width, "h": y, "w_pct": "100%", "url": None, "alt": f"{name} — {tagline}", "elems": band_elems})
    all_elements.extend(band_elems)

    def emit_project_grid(items: list[dict], prefix: str, accent: str) -> None:
        nonlocal y
        has_pills = any(p.get("tech") or p.get("role") for p in items)
        card_h = default_card_h if has_pills else 64.0
        num_rows = (len(items) + 1) // 2
        for row in range(num_rows):
            row_top = y
            row_h = card_h + (row_gap if row < num_rows - 1 else 6.0)
            for col in range(2):
                idx = row * 2 + col
                sx = col * half_w
                if idx < len(items):
                    item = items[idx]
                    cx = pad_x + col * (card_w + col_gap)
                    elems = [render_card(
                        cx, y, card_w, card_h,
                        item["title"], item["description"],
                        item.get("tech"), role=item.get("role"), accent=accent,
                    )]
                    url, alt = item.get("url"), item["title"]
                else:
                    elems, url, alt = [], None, ""
                slice_specs.append({
                    "name": f"{prefix}-{idx}.svg",
                    "x": sx, "y": row_top, "w": half_w, "h": row_h,
                    "w_pct": "50%", "url": url, "alt": alt, "elems": elems,
                })
                all_elements.extend(elems)
            y += row_h

    if personal:
        emit_project_grid(personal, "p", "#6366F1")

    if group:
        g_label_top = y
        y += 22.0
        lbl_elems = [render_section_label("GROUP PROJECTS", pad_x, y)]
        y += 12.0
        slice_specs.append({"name": "01-group-label.svg", "x": 0.0, "y": g_label_top, "w": width, "h": y - g_label_top, "w_pct": "100%", "url": None, "alt": "", "elems": lbl_elems})
        all_elements.extend(lbl_elems)
        emit_project_grid(group, "g", "#34D399")

    if oss:
        oss_hdr_top = y
        y += 22.0
        oss_hdr_elems = [render_section_label("OPEN SOURCE", pad_x, y)]
        y += 12.0
        panel_h = len(oss) * 28.0 + 18.0
        panel_top = y
        # Draw the outer OSS panel rect across all OSS slices (each slice clips to its own band)
        panel_rect = (
            f'  <rect x="{pad_x:.1f}" y="{panel_top:.1f}" width="{content_w:.1f}" '
            f'height="{panel_h:.1f}" rx="10" fill="#0D1117" fill-opacity="0.68" '
            f'stroke="#30363D" stroke-opacity="0.90" />'
        )
        # Top header + top 9px padding of the OSS panel
        slice_specs.append({
            "name": "02-oss-header.svg",
            "x": 0.0, "y": oss_hdr_top, "w": width, "h": (panel_top + 9.0) - oss_hdr_top,
            "w_pct": "100%", "url": None, "alt": "", "elems": oss_hdr_elems + [panel_rect],
        })
        all_elements.extend(oss_hdr_elems)

        ry = panel_top + 9.0
        for idx, item in enumerate(oss):
            row_h = 28.0
            oy = ry + 15.0
            repo = item["repo"]
            summary = truncate(item["summary"], 72)
            row_elems = [
                panel_rect,
                f'  <circle cx="{pad_x + 18:.1f}" cy="{oy - 4:.1f}" r="2.5" fill="#38BDF8" />',
                f'  <text x="{pad_x + 30:.1f}" y="{oy:.1f}" font-family="{FONT_STACK}" font-size="12.5">'
                f'<tspan font-weight="600" fill="#F0F6FC">{esc(repo)}</tspan>'
                f'<tspan fill="#8B949E">  —  {esc(summary)}</tspan></text>',
                f'  <text x="{width - pad_x - 16:.1f}" y="{oy:.1f}" text-anchor="end" font-family="{FONT_STACK}" font-size="11.5" fill="#8B949E">↗</text>',
            ]
            slice_specs.append({
                "name": f"oss-{idx}.svg",
                "x": 0.0, "y": ry, "w": width, "h": row_h,
                "w_pct": "100%", "url": item.get("url"), "alt": repo, "elems": row_elems,
            })
            ry += row_h
        y = panel_top + panel_h

    # Bottom band: bottom 9px of OSS panel (if any) + Skills + Interests + bottom padding
    bottom_top = ry if oss else y
    y = bottom_top + (28.0 if oss else 22.0)
    bottom_elems: list[str] = []
    if oss:
        bottom_elems.append(panel_rect)

    if skills:
        bottom_elems.append(render_section_label("SKILLS", pad_x, y))
        y += 14.0
        pill_widths = [max(52.0, text_w(s, 7.0) + 22.0) for s in skills]
        gap = 8.0
        total_w = sum(pill_widths) + gap * (len(skills) - 1)
        sx = (width - total_w) / 2.0
        for s, pw in zip(skills, pill_widths):
            bottom_elems.append(
                f'  <rect x="{sx:.1f}" y="{y:.1f}" width="{pw:.1f}" height="26" rx="6" '
                f'fill="#161B22" fill-opacity="0.85" stroke="#30363D" />'
            )
            bottom_elems.append(
                f'  <text x="{sx + pw / 2:.1f}" y="{y + 17:.1f}" text-anchor="middle" '
                f'font-family="{FONT_STACK}" font-size="11.5" font-weight="500" fill="#E6EDF3">{esc(s)}</text>'
            )
            sx += pw + gap
        y += 46.0

    if interests:
        bottom_elems.append(render_section_label("INTERESTS", pad_x, y))
        y += 14.0
        pill_widths = [max(52.0, text_w(item, 7.0) + 22.0) for item in interests]
        gap = 8.0
        total_w = sum(pill_widths) + gap * (len(interests) - 1)
        ix = (width - total_w) / 2.0
        for item, pw in zip(interests, pill_widths):
            bottom_elems.append(
                f'  <rect x="{ix:.1f}" y="{y:.1f}" width="{pw:.1f}" height="26" rx="6" '
                f'fill="#161B22" fill-opacity="0.85" stroke="#30363D" />'
            )
            bottom_elems.append(
                f'  <text x="{ix + pw / 2:.1f}" y="{y + 17:.1f}" text-anchor="middle" '
                f'font-family="{FONT_STACK}" font-size="11.5" font-weight="500" fill="#E6EDF3">{esc(item)}</text>'
            )
            ix += pw + gap
        y += 42.0

    master_h = y + 12.0
    slice_specs.append({
        "name": "99-bottom.svg",
        "x": 0.0, "y": bottom_top, "w": width, "h": master_h - bottom_top,
        "w_pct": "100%", "url": None, "alt": "", "elems": bottom_elems,
    })

    torus_defs, torus_body = generate_particle_torus(width / 2.0, master_h * 0.48)
    backdrop = f"""  <rect x="0.5" y="0.5" width="{width - 1:.0f}" height="{master_h - 1:.0f}" rx="14" fill="#0D1117" />
  <g clip-path="url(#card-clip)">
    <circle cx="0" cy="0" r="380" fill="url(#top-corner-light)" />
    <circle cx="{width:.0f}" cy="{master_h:.0f}" r="380" fill="url(#bottom-corner-light)" />
    <path d="M 14 1.5 L 160 1.5" stroke="#38BDF8" stroke-opacity="0.75" stroke-width="2" stroke-linecap="round" />
    <path d="M 1.5 14 L 1.5 120" stroke="#38BDF8" stroke-opacity="0.60" stroke-width="2" stroke-linecap="round" />
    <path d="M {width - 14:.0f} {master_h - 1.5:.1f} L {width - 160:.0f} {master_h - 1.5:.1f}" stroke="#38BDF8" stroke-opacity="0.75" stroke-width="2" stroke-linecap="round" />
    <path d="M {width - 1.5:.1f} {master_h - 14:.0f} L {width - 1.5:.1f} {master_h - 120:.0f}" stroke="#38BDF8" stroke-opacity="0.60" stroke-width="2" stroke-linecap="round" />
  </g>
  <rect x="0.5" y="0.5" width="{width - 1:.0f}" height="{master_h - 1:.0f}" rx="14" fill="none" stroke="url(#corner-border)" />
{torus_body}"""

    html_parts: list[str] = []
    for spec in slice_specs:
        svg_text = wrap_slice(
            spec["x"], spec["y"], spec["w"], spec["h"],
            width, master_h, torus_defs, backdrop, spec["elems"], spec["alt"],
        )
        (SLICES_DIR / spec["name"]).write_text(svg_text, encoding="utf-8")
        h_tag = hashlib.sha256(svg_text.encode("utf-8")).hexdigest()[:8]
        img = f'<img src="assets/slices/{spec["name"]}?v={h_tag}" alt="{esc(spec["alt"])}" width="{spec["w_pct"]}" />'
        if spec["url"]:
            html_parts.append(f'<a href="{esc(spec["url"])}">{img}</a>')
        else:
            html_parts.append(img)

    return html_parts


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    legacy_profile = ASSETS_DIR / "profile.svg"
    if legacy_profile.exists():
        legacy_profile.unlink()
    if SLICES_DIR.exists():
        shutil.rmtree(SLICES_DIR)
    SLICES_DIR.mkdir(parents=True, exist_ok=True)

    html_parts = build_slices_and_readme(data)
    links = data.get("links", [])
    nav_links = " · ".join(
        f'<a href="{esc(lnk["url"])}">{esc(lnk["label"])}</a>' for lnk in links
    )

    readme_lines = [
        '<p align="center">',
        "  " + "".join(html_parts),
        "</p>",
    ]
    if nav_links:
        readme_lines.extend(["", '<p align="center">', f"  <sub>{nav_links}</sub>", "</p>"])

    README_PATH.write_text("\n".join(readme_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
