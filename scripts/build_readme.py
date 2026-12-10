#!/usr/bin/env python3
"""
Builds a single unified README.md component (assets/profile.svg) from profile-data.json.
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
PROFILE_SVG_PATH = ASSETS_DIR / "profile.svg"

FONT_STACK = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"

ICON_PATHS: dict[str, str] = {
    "github": (
        '<path fill="#E6EDF3" fill-rule="evenodd" d="M6 1a5 5 0 0 0-1.58 9.74c.25.05.34-.11.34-.24v-.86c-1.4.3-1.69-.67-1.69-.67-.23-.58-.56-.73-.56-.73-.45-.31.04-.3.04-.3.5.03.77.52.77.52.44.76 1.17.54 1.46.41.04-.32.17-.54.31-.66-1.12-.13-2.29-.56-2.29-2.49 0-.55.2-1 .52-1.35-.05-.13-.23-.64.05-1.33 0 0 .42-.14 1.38.52a4.7 4.7 0 0 1 2.5 0c.96-.66 1.38-.52 1.38-.52.28.69.1 1.2.05 1.33.32.35.52.8.52 1.35 0 1.94-1.17 2.36-2.3 2.49.18.15.34.46.34.93v1.38c0 .13.09.29.34.24A5 5 0 0 0 6 1Z"/>'
    ),
    "linkedin": (
        '<path fill="#E6EDF3" d="M2.1 1.2a1.1 1.1 0 1 0 0 2.2 1.1 1.1 0 0 0 0-2.2ZM1.2 4.4h1.8v6.4H1.2V4.4Zm3.1 0H6v.9h.03c.26-.48.88-1 1.82-1 1.94 0 2.3 1.28 2.3 2.94v3.56H8.3V7.6c0-.76-.02-1.73-1.05-1.73-1.05 0-1.2.82-1.2 1.67v3.26H4.3V4.4Z"/>'
    ),
    "portfolio": (
        '<circle cx="6" cy="6" r="4.6" fill="none" stroke="#E6EDF3" stroke-width="1.1"/>'
        '<ellipse cx="6" cy="6" rx="2.1" ry="4.6" fill="none" stroke="#E6EDF3" stroke-width="1"/>'
        '<line x1="1.5" y1="6" x2="10.5" y2="6" stroke="#E6EDF3" stroke-width="1"/>'
    ),
    "email": (
        '<rect x="1.2" y="2.4" width="9.6" height="7.2" rx="1.2" fill="none" stroke="#E6EDF3" stroke-width="1.1"/>'
        '<path d="M1.6 3 6 6.4 10.4 3" fill="none" stroke="#E6EDF3" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"/>'
    ),
    "x": (
        '<path fill="#E6EDF3" d="M7.1 5.2 10.6 1.2h-.85L6.7 4.7 4.3 1.2H1.5l3.7 5.3-3.7 4.3h.85l3.2-3.7 2.6 3.7H11L7.1 5.2Zm-1.1 1.3-.38-.54L2.6 1.9h1.3l2.35 3.35.38.54 3.05 4.35H8.4L6 6.5Z"/>'
    ),
}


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
    """
    Generates a dense, glowing circular particle torus (hollow center, Gaussian
    radial scatter, violet/indigo/light-blue/mint + white sparkles) split across
    3 rotating layers for smooth, organic motion with zero scripts.
    """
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
        # Gaussian-like radial scatter around r_mid for dense ring + misty edges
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

        layer_idx = i % 3
        layers[layer_idx].append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{dot_r:.2f}" '
            f'fill="{color}" fill-opacity="{opacity:.2f}" />'
        )

    defs = f"""    <radialGradient id="torus-aura" cx="50%" cy="50%" r="50%">
      <stop offset="16%" stop-color="#0D1117" stop-opacity="0" />
      <stop offset="44%" stop-color="#7C3AED" stop-opacity="0.30" />
      <stop offset="60%" stop-color="#38BDF8" stop-opacity="0.16" />
      <stop offset="80%" stop-color="#6366F1" stop-opacity="0.06" />
      <stop offset="100%" stop-color="#0D1117" stop-opacity="0" />
    </radialGradient>"""

    body = f"""  <!-- Centered glowing particle torus -->
  <g transform="translate({cx:.1f}, {cy:.1f})">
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


def build_profile_svg(data: dict) -> str:
    width = 860.0
    pad_x = 42.0
    content_w = width - 2 * pad_x
    col_gap = 16.0
    card_w = (content_w - col_gap) / 2.0
    card_h = 88.0
    row_gap = 14.0

    name = data.get("name", "Developer")
    tagline = data.get("tagline", "")
    personal = data.get("personal_projects", [])
    group = data.get("group_projects", [])
    oss = data.get("open_source", [])
    skills = data.get("skills", [])
    interests = data.get("interests", [])
    links = data.get("links", [])

    elements: list[str] = []
    y = 44.0

    # Header (centered)
    elements.append(
        f'  <text x="{width / 2:.1f}" y="{y + 22:.1f}" text-anchor="middle" '
        f'font-family="{FONT_STACK}" font-size="28" font-weight="700" '
        f'letter-spacing="-0.5" fill="#F0F6FC">{esc(name)}</text>'
    )
    elements.append(
        f'  <text x="{width / 2:.1f}" y="{y + 45:.1f}" text-anchor="middle" '
        f'font-family="{FONT_STACK}" font-size="13.5" fill="#8B949E">{esc(truncate(tagline, 78))}</text>'
    )
    y += 74.0

    # Personal Projects
    if personal:
        has_pills = any(p.get("tech") for p in personal)
        p_card_h = card_h if has_pills else 64.0
        elements.append(render_section_label("PERSONAL PROJECTS", pad_x, y))
        y += 12.0
        for idx, item in enumerate(personal):
            col = idx % 2
            row = idx // 2
            cx = pad_x + col * (card_w + col_gap)
            cy = y + row * (p_card_h + row_gap)
            elements.append(
                render_card(
                    cx,
                    cy,
                    card_w,
                    p_card_h,
                    item["title"],
                    item["description"],
                    item.get("tech"),
                    accent="#6366F1",
                )
            )
        rows = (len(personal) + 1) // 2
        y += rows * p_card_h + (rows - 1) * row_gap + 28.0

    # Group Projects
    if group:
        has_pills = any(p.get("tech") or p.get("role") for p in group)
        g_card_h = card_h if has_pills else 64.0
        elements.append(render_section_label("GROUP PROJECTS", pad_x, y))
        y += 12.0
        for idx, item in enumerate(group):
            col = idx % 2
            row = idx // 2
            cx = pad_x + col * (card_w + col_gap)
            cy = y + row * (g_card_h + row_gap)
            elements.append(
                render_card(
                    cx,
                    cy,
                    card_w,
                    g_card_h,
                    item["title"],
                    item["description"],
                    item.get("tech"),
                    role=item.get("role"),
                    accent="#34D399",
                )
            )
        rows = (len(group) + 1) // 2
        y += rows * g_card_h + (rows - 1) * row_gap + 28.0

    # Open Source
    if oss:
        elements.append(render_section_label("OPEN SOURCE", pad_x, y))
        y += 12.0
        panel_h = len(oss) * 28.0 + 18.0
        elements.append(
            f'  <rect x="{pad_x:.1f}" y="{y:.1f}" width="{content_w:.1f}" '
            f'height="{panel_h:.1f}" rx="10" fill="#0D1117" fill-opacity="0.68" '
            f'stroke="#30363D" stroke-opacity="0.90" />'
        )
        oy = y + 24.0
        for item in oss:
            repo = item["repo"]
            summary = truncate(item["summary"], 72)
            elements.append(
                f'  <circle cx="{pad_x + 18:.1f}" cy="{oy - 4:.1f}" r="2.5" fill="#38BDF8" />'
            )
            elements.append(
                f'  <text x="{pad_x + 30:.1f}" y="{oy:.1f}" font-family="{FONT_STACK}" font-size="12.5">'
                f'<tspan font-weight="600" fill="#F0F6FC">{esc(repo)}</tspan>'
                f'<tspan fill="#8B949E">  —  {esc(summary)}</tspan></text>'
            )
            oy += 28.0
        y += panel_h + 26.0

    # Skills (centered single row of dark-glass pills)
    if skills:
        elements.append(render_section_label("SKILLS", pad_x, y))
        y += 14.0
        pill_widths = [max(52.0, text_w(s, 7.0) + 22.0) for s in skills]
        gap = 8.0
        total_w = sum(pill_widths) + gap * (len(skills) - 1)
        sx = (width - total_w) / 2.0
        for s, pw in zip(skills, pill_widths):
            elements.append(
                f'  <rect x="{sx:.1f}" y="{y:.1f}" width="{pw:.1f}" height="26" rx="6" '
                f'fill="#161B22" fill-opacity="0.85" stroke="#30363D" />'
            )
            elements.append(
                f'  <text x="{sx + pw / 2:.1f}" y="{y + 17:.1f}" text-anchor="middle" '
                f'font-family="{FONT_STACK}" font-size="11.5" font-weight="500" fill="#E6EDF3">{esc(s)}</text>'
            )
            sx += pw + gap
        y += 48.0

    # Interests (optional centered single row of dark-glass pills)
    if interests:
        elements.append(render_section_label("INTERESTS", pad_x, y))
        y += 14.0
        pill_widths = [max(52.0, text_w(item, 7.0) + 22.0) for item in interests]
        gap = 8.0
        total_w = sum(pill_widths) + gap * (len(interests) - 1)
        ix = (width - total_w) / 2.0
        for item, pw in zip(interests, pill_widths):
            elements.append(
                f'  <rect x="{ix:.1f}" y="{y:.1f}" width="{pw:.1f}" height="26" rx="6" '
                f'fill="#161B22" fill-opacity="0.85" stroke="#30363D" />'
            )
            elements.append(
                f'  <text x="{ix + pw / 2:.1f}" y="{y + 17:.1f}" text-anchor="middle" '
                f'font-family="{FONT_STACK}" font-size="11.5" font-weight="500" fill="#E6EDF3">{esc(item)}</text>'
            )
            ix += pw + gap
        y += 48.0

    # External Links (centered minimal footer inside component)
    if links:
        elements.append(
            f'  <line x1="{pad_x:.1f}" y1="{y:.1f}" x2="{width - pad_x:.1f}" y2="{y:.1f}" '
            f'stroke="#21262D" stroke-width="1" />'
        )
        y += 18.0
        link_widths = [max(64.0, text_w(lnk["label"], 6.9) + 34.0) for lnk in links]
        gap = 10.0
        total_w = sum(link_widths) + gap * (len(links) - 1)
        lx = (width - total_w) / 2.0
        for lnk, lw in zip(links, link_widths):
            icon_svg = ICON_PATHS.get(lnk.get("icon", "portfolio").lower(), ICON_PATHS["portfolio"])
            elements.append(
                f'  <rect x="{lx:.1f}" y="{y:.1f}" width="{lw:.1f}" height="28" rx="6" '
                f'fill="#161B22" fill-opacity="0.85" stroke="#30363D" />'
            )
            elements.append(
                f'  <g transform="translate({lx + 10:.1f}, {y + 8:.1f})">{icon_svg}</g>'
            )
            elements.append(
                f'  <text x="{lx + 27:.1f}" y="{y + 18:.1f}" font-family="{FONT_STACK}" '
                f'font-size="11.5" font-weight="500" fill="#E6EDF3">{esc(lnk["label"])}</text>'
            )
            lx += lw + gap
        y += 46.0

    height = y + 10.0
    torus_defs, torus_body = generate_particle_torus(width / 2.0, height * 0.47)
    elements_block = "\n".join(elements)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" width="{width:.0f}" height="{height:.0f}" role="img" aria-label="{esc(name)} — {esc(tagline)}">
  <defs>
    <clipPath id="card-clip">
      <rect x="0.5" y="0.5" width="{width - 1:.0f}" height="{height - 1:.0f}" rx="14" />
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
      .ring-layer-1 {{
        animation: spin-cw 52s linear infinite;
      }}
      .ring-layer-2 {{
        animation: spin-ccw 38s linear infinite;
      }}
      .ring-layer-3 {{
        animation: spin-cw 28s linear infinite, breathe 7s ease-in-out infinite;
      }}
      @keyframes spin-cw {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
      }}
      @keyframes spin-ccw {{
        from {{ transform: rotate(360deg); }}
        to {{ transform: rotate(0deg); }}
      }}
      @keyframes breathe {{
        0%, 100% {{ opacity: 0.72; }}
        50% {{ opacity: 1.0; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .ring-layer-1, .ring-layer-2, .ring-layer-3 {{
          animation: none;
        }}
      }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="{width - 1:.0f}" height="{height - 1:.0f}" rx="14" fill="#0D1117" />

  <!-- Top & bottom corner blue light effects -->
  <g clip-path="url(#card-clip)">
    <circle cx="0" cy="0" r="380" fill="url(#top-corner-light)" />
    <circle cx="{width:.0f}" cy="{height:.0f}" r="380" fill="url(#bottom-corner-light)" />
    <path d="M 14 1.5 L 160 1.5" stroke="#38BDF8" stroke-opacity="0.75" stroke-width="2" stroke-linecap="round" />
    <path d="M 1.5 14 L 1.5 120" stroke="#38BDF8" stroke-opacity="0.60" stroke-width="2" stroke-linecap="round" />
    <path d="M {width - 14:.0f} {height - 1.5:.1f} L {width - 160:.0f} {height - 1.5:.1f}" stroke="#38BDF8" stroke-opacity="0.75" stroke-width="2" stroke-linecap="round" />
    <path d="M {width - 1.5:.1f} {height - 14:.0f} L {width - 1.5:.1f} {height - 120:.0f}" stroke="#38BDF8" stroke-opacity="0.60" stroke-width="2" stroke-linecap="round" />
  </g>

  <rect x="0.5" y="0.5" width="{width - 1:.0f}" height="{height - 1:.0f}" rx="14" fill="none" stroke="url(#corner-border)" />

{torus_body}

{elements_block}
</svg>
"""


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    # Remove legacy split assets if present
    for legacy_file in (ASSETS_DIR / "hero.svg",):
        if legacy_file.exists():
            legacy_file.unlink()
    for legacy_dir in (ASSETS_DIR / "cards", ASSETS_DIR / "badges", ASSETS_DIR / "links"):
        if legacy_dir.exists():
            shutil.rmtree(legacy_dir)

    svg_content = build_profile_svg(data)
    PROFILE_SVG_PATH.write_text(svg_content, encoding="utf-8")
    svg_hash = hashlib.sha256(svg_content.encode("utf-8")).hexdigest()[:8]

    name = data.get("name", "Developer")
    tagline = data.get("tagline", "")
    links = data.get("links", [])
    nav_links = " · ".join(
        f'<a href="{esc(lnk["url"])}">{esc(lnk["label"])}</a>' for lnk in links
    )

    readme_lines = [
        '<p align="center">',
        f'  <img src="assets/profile.svg?v={svg_hash}" alt="{esc(name)} — {esc(tagline)}" width="100%" />',
        "</p>",
    ]
    if nav_links:
        readme_lines.extend(
            [
                "",
                '<p align="center">',
                f"  <sub>{nav_links}</sub>",
                "</p>",
            ]
        )

    README_PATH.write_text("\n".join(readme_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
