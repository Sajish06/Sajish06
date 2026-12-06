#!/usr/bin/env python3
"""
Builds README.md and all SVG assets from profile-data.json.
Zero external dependencies (Python 3.10+ standard library only).
"""

from __future__ import annotations

import html
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "profile-data.json"
README_PATH = ROOT / "README.md"
ASSETS_DIR = ROOT / "assets"
CARDS_DIR = ASSETS_DIR / "cards"
BADGES_DIR = ASSETS_DIR / "badges"
LINKS_DIR = ASSETS_DIR / "links"

FONT_STACK = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"

RING_COLORS = ("#6366F1", "#38BDF8", "#34D399")


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "item"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def truncate(text: str, max_len: int) -> str:
    text = text.strip()
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rstrip() + "…"


def estimate_text_width(text: str, char_width: float = 7.1) -> float:
    return round(len(text) * char_width, 1)


def clean_dir(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for item in directory.glob("*.svg"):
        item.unlink()


def generate_hero_svg(name: str, tagline: str) -> str:
    width, height = 840, 210
    cx, cy = 685, 105
    radius = 66.0
    tilt = math.radians(64.0)
    rot = math.radians(-16.0)
    steps = 16
    duration = 16.0
    num_dots = 24

    cos_tilt = math.cos(tilt)
    sin_tilt = math.sin(tilt)
    cos_rot = math.cos(rot)
    sin_rot = math.sin(rot)

    keyframe_lines: list[str] = []
    for step in range(steps + 1):
        pct = (step / steps) * 100.0
        theta = 2.0 * math.pi * (step / steps)
        x0 = radius * math.cos(theta)
        y0 = radius * math.sin(theta) * cos_tilt
        z0 = math.sin(theta) * sin_tilt

        x = x0 * cos_rot - y0 * sin_rot
        y = x0 * sin_rot + y0 * cos_rot

        depth = (z0 + 1.0) / 2.0
        scale = 0.50 + 0.65 * depth
        opacity = 0.22 + 0.78 * depth

        keyframe_lines.append(
            f"      {pct:.2f}% {{ transform: translate({x:.2f}px, {y:.2f}px) scale({scale:.3f}); opacity: {opacity:.3f}; }}"
        )

    keyframes_css = "\n".join(keyframe_lines)

    dots_svg: list[str] = []
    for i in range(num_dots):
        color = RING_COLORS[i % len(RING_COLORS)]
        delay = -(i / num_dots) * duration
        dots_svg.append(
            f'    <circle class="dot" cx="0" cy="0" r="3.4" fill="{color}" '
            f'filter="url(#dot-glow)" style="animation-delay: {delay:.3f}s;" />'
        )

    ring_ry = radius * cos_tilt
    dots_block = "\n".join(dots_svg)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{esc(name)} — {esc(tagline)}">
  <defs>
    <linearGradient id="accent-bar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#6366F1" />
      <stop offset="50%" stop-color="#38BDF8" />
      <stop offset="100%" stop-color="#34D399" />
    </linearGradient>
    <radialGradient id="ambient-glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#6366F1" stop-opacity="0.16" />
      <stop offset="55%" stop-color="#38BDF8" stop-opacity="0.06" />
      <stop offset="100%" stop-color="#0D1117" stop-opacity="0" />
    </radialGradient>
    <filter id="dot-glow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="2.2" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <style>
      .name {{
        font-family: {FONT_STACK};
        font-size: 34px;
        font-weight: 700;
        fill: #F0F6FC;
        letter-spacing: -0.02em;
      }}
      .tagline {{
        font-family: {FONT_STACK};
        font-size: 14.5px;
        font-weight: 400;
        fill: #8B949E;
      }}
      .dot {{
        animation: orbit {duration:.1f}s linear infinite;
        will-change: transform, opacity;
      }}
      @keyframes orbit {{
{keyframes_css}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .dot {{
          animation: none;
        }}
      }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="12" fill="#0D1117" stroke="#21262D" />

  <!-- Subtle ambient glow behind 3D ring -->
  <circle cx="{cx}" cy="{cy}" r="108" fill="url(#ambient-glow)" />

  <!-- Left header text -->
  <rect x="44" y="68" width="36" height="3" rx="1.5" fill="url(#accent-bar)" />
  <text x="44" y="108" class="name">{esc(name)}</text>
  <text x="44" y="136" class="tagline">{esc(truncate(tagline, 72))}</text>

  <!-- Right 3D-perspective rotating dot ring -->
  <g transform="translate({cx}, {cy})">
    <ellipse cx="0" cy="0" rx="{radius:.2f}" ry="{ring_ry:.2f}" transform="rotate(-16)" fill="none" stroke="#30363D" stroke-opacity="0.35" stroke-width="1" />
{dots_block}
  </g>
</svg>
"""


def generate_project_card_svg(
    title: str,
    description: str,
    tech: str,
    role: str | None = None,
    accent: str = "#6366F1",
) -> str:
    width, height = 410, 114
    desc_text = truncate(description, 56)
    title_text = truncate(title, 34)

    tech_w = max(44.0, estimate_text_width(tech, 6.6) + 18.0)
    pills = [
        f'  <rect x="20" y="76" width="{tech_w:.1f}" height="22" rx="6" fill="#0D1117" stroke="#30363D" />',
        f'  <text x="{20 + tech_w / 2:.1f}" y="91" text-anchor="middle" font-family="{MONO_STACK}" font-size="11" fill="#38BDF8">{esc(tech)}</text>',
    ]

    if role:
        role_x = 20 + tech_w + 8
        role_w = max(48.0, estimate_text_width(role, 6.6) + 18.0)
        pills.extend(
            [
                f'  <rect x="{role_x:.1f}" y="76" width="{role_w:.1f}" height="22" rx="6" fill="#0D1117" stroke="#34D399" stroke-opacity="0.45" />',
                f'  <text x="{role_x + role_w / 2:.1f}" y="91" text-anchor="middle" font-family="{MONO_STACK}" font-size="11" fill="#34D399">{esc(role)}</text>',
            ]
        )

    pills_block = "\n".join(pills)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{esc(title)}">
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="#161B22" stroke="#30363D" />
  <circle cx="24" cy="27" r="3.5" fill="{accent}" />
  <text x="35" y="32" font-family="{FONT_STACK}" font-size="15" font-weight="600" fill="#F0F6FC">{esc(title_text)}</text>
  <text x="388" y="32" text-anchor="end" font-family="{FONT_STACK}" font-size="14" fill="#8B949E">↗</text>
  <text x="20" y="56" font-family="{FONT_STACK}" font-size="12.5" fill="#8B949E">{esc(desc_text)}</text>
{pills_block}
</svg>
"""


def generate_skill_badge_svg(skill: str) -> str:
    height = 28
    width = max(56, int(round(estimate_text_width(skill, 7.2) + 24)))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{esc(skill)}">
  <defs>
    <linearGradient id="glass" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#21262D" />
      <stop offset="100%" stop-color="#12161C" />
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="6" fill="url(#glass)" stroke="#30363D" />
  <text x="{width / 2:.1f}" y="18" text-anchor="middle" font-family="{FONT_STACK}" font-size="12" font-weight="500" fill="#E6EDF3">{esc(skill)}</text>
</svg>
"""


ICON_PATHS: dict[str, str] = {
    "github": (
        '<path fill="#E6EDF3" fill-rule="evenodd" d="M7 1.2a5.8 5.8 0 0 0-1.83 11.3c.29.05.4-.13.4-.28v-1c-1.62.35-1.96-.78-1.96-.78-.26-.67-.65-.85-.65-.85-.53-.36.04-.35.04-.35.58.04.89.6.89.6.52.89 1.36.63 1.7.48.05-.37.2-.63.36-.77-1.29-.15-2.65-.65-2.65-2.88 0-.64.23-1.16.6-1.57-.06-.15-.26-.74.06-1.54 0 0 .49-.16 1.6.6a5.5 5.5 0 0 1 2.9 0c1.1-.76 1.6-.6 1.6-.6.32.8.12 1.39.06 1.54.37.41.6.93.6 1.57 0 2.24-1.36 2.73-2.66 2.88.21.18.4.54.4 1.08v1.6c0 .15.1.33.4.28A5.8 5.8 0 0 0 7 1.2Z"/>'
    ),
    "linkedin": (
        '<path fill="#E6EDF3" d="M2.5 1.5A1.25 1.25 0 1 0 2.5 4a1.25 1.25 0 0 0 0-2.5ZM1.4 5.2h2.2v7.3H1.4V5.2Zm3.6 0h2.1v1h.03c.3-.56 1.02-1.15 2.1-1.15 2.24 0 2.66 1.48 2.66 3.4v4.05H9.7V8.9c0-.86-.02-1.96-1.2-1.96-1.2 0-1.38.94-1.38 1.9v3.66H5V5.2Z"/>'
    ),
    "portfolio": (
        '<circle cx="7" cy="7" r="5.3" fill="none" stroke="#E6EDF3" stroke-width="1.2"/>'
        '<ellipse cx="7" cy="7" rx="2.4" ry="5.3" fill="none" stroke="#E6EDF3" stroke-width="1.1"/>'
        '<line x1="1.8" y1="7" x2="12.2" y2="7" stroke="#E6EDF3" stroke-width="1.1"/>'
    ),
    "email": (
        '<rect x="1.5" y="2.8" width="11" height="8.4" rx="1.4" fill="none" stroke="#E6EDF3" stroke-width="1.2"/>'
        '<path d="M2 3.4 7 7.4l5-4" fill="none" stroke="#E6EDF3" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>'
    ),
    "x": (
        '<path fill="#E6EDF3" d="M8.3 6.1 12.4 1.5h-1l-3.5 4-2.8-4H1.8l4.3 6.1-4.3 4.9h1l3.7-4.2 3 4.2h3.3L8.3 6.1Zm-1.3 1.5-.4-.6L3.1 2.3h1.5l2.7 3.8.4.6 3.5 4.9H9.7L7 7.6Z"/>'
    ),
}


def generate_link_badge_svg(label: str, icon: str) -> str:
    height = 30
    text_w = estimate_text_width(label, 7.1)
    width = max(68, int(round(text_w + 40)))
    icon_markup = ICON_PATHS.get(icon.lower(), ICON_PATHS["portfolio"])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{esc(label)}">
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="7" fill="#161B22" stroke="#30363D" />
  <g transform="translate(11, 8)">
    {icon_markup}
  </g>
  <text x="31" y="19" font-family="{FONT_STACK}" font-size="12" font-weight="500" fill="#E6EDF3">{esc(label)}</text>
</svg>
"""


def build_two_col_grid(items: list[dict], prefix: str, is_group: bool = False) -> str:
    if not items:
        return ""
    rows: list[str] = ["<table>"]
    accent = "#34D399" if is_group else "#6366F1"
    for idx in range(0, len(items), 2):
        rows.append("  <tr>")
        for col in range(2):
            if idx + col < len(items):
                item = items[idx + col]
                card_name = f"{prefix}-{idx + col}.svg"
                svg = generate_project_card_svg(
                    title=item["title"],
                    description=item["description"],
                    tech=item["tech"],
                    role=item.get("role") if is_group else None,
                    accent=accent,
                )
                (CARDS_DIR / card_name).write_text(svg, encoding="utf-8")
                url = esc(item["url"])
                alt = esc(item["title"])
                rows.append(
                    f'    <td width="50%" valign="top">'
                    f'<a href="{url}"><img src="assets/cards/{card_name}" alt="{alt}" width="100%" /></a>'
                    f"</td>"
                )
            else:
                rows.append('    <td width="50%"></td>')
        rows.append("  </tr>")
    rows.append("</table>")
    return "\n".join(rows)


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    clean_dir(CARDS_DIR)
    clean_dir(BADGES_DIR)
    clean_dir(LINKS_DIR)

    name = data.get("name", "Developer")
    tagline = data.get("tagline", "")

    # 1. Hero SVG
    hero_svg = generate_hero_svg(name, tagline)
    (ASSETS_DIR / "hero.svg").write_text(hero_svg, encoding="utf-8")

    # 2. Personal Projects (2-column grid)
    personal_grid = build_two_col_grid(
        data.get("personal_projects", []), prefix="personal", is_group=False
    )

    # 3. Group Projects (2-column grid with role tag)
    group_grid = build_two_col_grid(
        data.get("group_projects", []), prefix="group", is_group=True
    )

    # 4. Open Source Contributions
    oss_lines: list[str] = []
    for item in data.get("open_source", []):
        repo = item["repo"]
        summary = item["summary"]
        url = item["url"]
        oss_lines.append(f"- **[{repo}]({url})** — {summary}")
    oss_block = "\n".join(oss_lines)

    # 5. Skills badges
    skill_imgs: list[str] = []
    for idx, skill in enumerate(data.get("skills", [])):
        badge_file = f"{idx:02d}-{slugify(skill)}.svg"
        (BADGES_DIR / badge_file).write_text(
            generate_skill_badge_svg(skill), encoding="utf-8"
        )
        skill_imgs.append(
            f'<img src="assets/badges/{badge_file}" alt="{esc(skill)}" height="28" />'
        )
    skills_block = "\n  ".join(skill_imgs)

    # 6. External links footer
    link_imgs: list[str] = []
    for idx, link in enumerate(data.get("links", [])):
        label = link["label"]
        icon = link.get("icon", "portfolio")
        url = link["url"]
        link_file = f"{idx:02d}-{slugify(label)}.svg"
        (LINKS_DIR / link_file).write_text(
            generate_link_badge_svg(label, icon), encoding="utf-8"
        )
        link_imgs.append(
            f'<a href="{esc(url)}"><img src="assets/links/{link_file}" alt="{esc(label)}" height="30" /></a>'
        )
    links_block = "\n  ".join(link_imgs)

    sections: list[str] = [
        f'<p align="center">\n  <img src="assets/hero.svg" alt="{esc(name)} — {esc(tagline)}" width="100%" />\n</p>',
    ]

    if personal_grid:
        sections.append(f"### Personal Projects\n\n{personal_grid}")

    if group_grid:
        sections.append(f"### Group Projects\n\n{group_grid}")

    if oss_block:
        sections.append(f"### Open Source\n\n{oss_block}")

    if skills_block:
        sections.append(
            f'### Skills\n\n<p align="center">\n  {skills_block}\n</p>'
        )

    if links_block:
        sections.append(
            f'---\n\n<p align="center">\n  {links_block}\n</p>'
        )

    readme_content = "\n\n".join(sections) + "\n"
    README_PATH.write_text(readme_content, encoding="utf-8")


if __name__ == "__main__":
    main()
