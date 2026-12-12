# /// script
# requires-python = ">=3.15"
# dependencies = ["playwright==1.66.0"]
# ///
"""Measure how GitHub draws each Mermaid chart on a README page.

Opens the page signed out at each viewport width, finds every rendered
Mermaid chart, and records the chart's natural size (its SVG viewBox), the
size GitHub drew it at, and the width of the content area. Writes
results.json, results.md and a screenshot of each chart.

    uv run scripts/measure.py --install      # once: fetch Playwright's Chromium
    uv run scripts/measure.py                # measure the default page
    uv run scripts/measure.py --url https://github.com/OWNER/REPO --widths 1280,375

The page must be public: the script doesn't sign in.
"""

import argparse
import json
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

DEFAULT_URL = "https://github.com/tcrossland/mermaid-render-scratch"
DEFAULT_WIDTHS = (1280, 375)
VIEWPORT_HEIGHT = 900
CHART = 'article.markdown-body section[data-type="mermaid"]'
# Mermaid marks its own SVG with aria-roledescription; icons in the frame don't have it.
CHART_SVG = "svg[aria-roledescription]"
# The nearest heading above each chart, in page order.
HEADINGS_JS = """() => {
  const els = document.querySelectorAll(
    'article.markdown-body :is(h1, h2, h3), article.markdown-body section[data-type="mermaid"]');
  let h = '';
  const out = [];
  for (const e of els) { if (e.tagName === 'SECTION') out.push(h); else h = e.textContent.trim(); }
  return out;
}"""


@dataclass(frozen=True)
class Drawn:
    width: int
    content_width: int
    frame_w: float
    frame_h: float
    svg_w: float
    svg_h: float


@dataclass(frozen=True)
class Chart:
    index: int
    heading: str
    natural_w: float
    natural_h: float
    drawn: tuple[Drawn, ...]


def scale(natural_w: float, drawn_w: float) -> float:
    return round(drawn_w / natural_w, 2) if natural_w else 0.0


def table(charts: list[Chart], widths: tuple[int, ...], url: str, day: str) -> str:
    """Render the results as a Markdown table, one row per chart."""
    head = ["Chart", "Natural size"] + [f"At {w} px: drawn (scale), frame height" for w in widths]
    lines = [
        f"Measured {day} from <{url}>, signed out, with `scripts/measure.py`.",
        "",
        "| " + " | ".join(head) + " |",
        "|" + "---|" * len(head),
    ]
    for c in charts:
        cells = [c.heading, f"{c.natural_w:.0f} × {c.natural_h:.0f}"]
        for d in c.drawn:
            cells.append(f"{d.svg_w:.0f} × {d.svg_h:.0f} ({scale(c.natural_w, d.svg_w)}), {d.frame_h:.0f}")
        lines.append("| " + " | ".join(cells) + " |")
    content = ", ".join(f"{d.content_width} px at {d.width} px" for d in charts[0].drawn) if charts else "none"
    lines += ["", f"Content area: {content}."]
    return "\n".join(lines) + "\n"


def measure_width(browser, url: str, width: int, shots: Path) -> list[dict]:
    """Measure every chart on the page at one viewport width."""
    page = browser.new_page(viewport={"width": width, "height": VIEWPORT_HEIGHT})
    page.goto(url, wait_until="networkidle")
    sections = page.locator(CHART)
    content_width = round(page.locator("article.markdown-body").bounding_box()["width"])
    headings = page.evaluate(HEADINGS_JS)
    found = []
    for i in range(sections.count()):
        section = sections.nth(i)
        # GitHub renders a chart once it scrolls into view.
        section.scroll_into_view_if_needed()
        frame_el = section.locator("iframe.render-viewer")
        frame_el.wait_for(state="attached", timeout=15_000)
        frame = frame_el.element_handle().content_frame()
        svg = frame.locator(CHART_SVG)
        svg.wait_for(timeout=15_000)
        natural = svg.evaluate("s => [s.viewBox.baseVal.width, s.viewBox.baseVal.height]")
        # The SVG element keeps its natural height when the viewBox scales the drawing
        # down to fit the width, so the drawing's height follows from the width.
        drawn_w = svg.bounding_box()["width"]
        drawn_h = natural[1] * drawn_w / natural[0] if natural[0] else 0.0
        box = frame_el.bounding_box()
        heading = headings[i] if i < len(headings) else ""
        shot = shots / str(width) / f"{i + 1:02d}.png"
        shot.parent.mkdir(parents=True, exist_ok=True)
        section.screenshot(path=shot)
        found.append({
            "index": i + 1,
            "heading": heading,
            "natural": natural,
            "drawn": Drawn(width, content_width, box["width"], box["height"], drawn_w, drawn_h),
        })
    page.close()
    return found


def merge(per_width: list[list[dict]]) -> list[Chart]:
    """Join each chart's measurements across widths into one record."""
    return [
        Chart(
            index=first["index"],
            heading=first["heading"],
            natural_w=first["natural"][0],
            natural_h=first["natural"][1],
            drawn=tuple(run[n]["drawn"] for run in per_width),
        )
        for n, first in enumerate(per_width[0])
    ]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default=DEFAULT_URL)
    ap.add_argument("--widths", default=",".join(map(str, DEFAULT_WIDTHS)), help="comma-separated viewport widths")
    ap.add_argument("--out", type=Path, default=Path("results"))
    ap.add_argument("--install", action="store_true", help="install Playwright's Chromium and exit")
    ap.add_argument("--with-deps", action="store_true", help="with --install, also install Chromium's system libraries (Linux CI)")
    args = ap.parse_args()

    if args.install:
        deps = ["--with-deps"] if args.with_deps else []
        return subprocess.run([sys.executable, "-m", "playwright", "install", *deps, "chromium"]).returncode

    from playwright.sync_api import sync_playwright

    widths = tuple(int(w) for w in args.widths.split(","))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        per_width = [measure_width(browser, args.url, w, args.out / "screens") for w in widths]
        browser.close()

    counts = {len(run) for run in per_width}
    if len(counts) != 1:
        print(f"chart counts differ between widths: {[len(r) for r in per_width]}", file=sys.stderr)
        return 1

    charts = merge(per_width)
    day = date.today().isoformat()
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "results.json").write_text(
        json.dumps({"url": args.url, "date": day, "widths": widths, "charts": [asdict(c) for c in charts]}, indent=1) + "\n"
    )
    (args.out / "results.md").write_text(table(charts, widths, args.url, day))
    print(f"{len(charts)} charts measured at {', '.join(map(str, widths))} px; wrote {args.out}/results.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
