"""Draw the README images from the committed data, so their numbers can't drift from the dashboard.

    python docs/build_readme_figures.py

Each figure is laid out as a small HTML page, then rendered by Edge or Chrome in four versions
(light/dark, desktop/phone) into docs/images/readme/. The README picks one with <picture>.
Needs Pillow (pip install pillow), and an internet connection the first time for the font.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUT = ROOT / "docs" / "images" / "readme"
WIDTH = {"desktop": 880, "phone": 390}
ENGLAND, LONDON = "E92000001", "E12000007"

CSS = """
@import url("https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap");
* { box-sizing: border-box; margin: 0; }
html, body { background: transparent; }
body { font-family: "Plus Jakarta Sans", "Segoe UI", sans-serif; line-height: 1.35; color: var(--text);
  width: var(--w); -webkit-font-smoothing: antialiased; }
/* The same colours as the Power BI report: amber for London, lilac for everywhere else. */
.light { --text: #1F1A2E; --muted: #5F5A6E; --card: #FFFFFF; --line: #DAD5EA; --track: #E9E6F4; --edge: transparent;
  --accent: #E58A12; --accent-2: #FFC457; --accent-text: #8A4F00; --bar: #8E82C9; --bar-2: #B9B0E6;
  --panel: radial-gradient(70% 90% at 0 0, #FCE7C4, transparent), radial-gradient(70% 100% at 100% 100%, #CFC7F4, transparent), #EFEDF8;
  --ink: linear-gradient(160deg, #231A3D, #55409A); }
.dark { --text: #F4F2FA; --muted: #B0A9C4; --card: #211B33; --line: #3D3555; --track: #352D4D; --edge: #2E2644;
  --accent: #F0A02E; --accent-2: #FFCF73; --accent-text: #FFC457; --bar: #8E82C9; --bar-2: #B9B0E6;
  --panel: radial-gradient(60% 80% at 0 0, #35261F, transparent), radial-gradient(70% 100% at 100% 100%, #2C2250, transparent), #151022;
  --ink: linear-gradient(160deg, #33265E, #5D47A8); }
.panel { background: var(--panel); background-origin: border-box; border: 1px solid var(--edge); border-radius: 24px; padding: 16px; display: grid; gap: 14px; }
.card { background: var(--card); border-radius: 18px; padding: 22px 24px; }
.ink { background: var(--ink); color: #FFFFFF; }
h1, p, .sub { text-wrap: pretty; }
h2 { text-wrap: balance; }
h2 { font-size: 19px; font-weight: 700; letter-spacing: -.02em; line-height: 1.2; }
.sub { font-size: 14px; color: var(--muted); margin-top: 4px; }
.note { font-size: 13.5px; color: var(--muted); margin-top: 18px; }
.ink .sub, .ink .note { color: #D5CFEA; }

.hero { grid-template-columns: 1fr 400px; padding: 16px 16px 16px 36px; gap: 32px; }
.hero .copy { display: flex; flex-direction: column; padding: 20px 0 14px; }
.hero .kick { font-size: 15px; font-weight: 600; color: var(--accent-text); }
.hero h1 { font-size: 37px; line-height: 1.1; letter-spacing: -.04em; font-weight: 700; margin: 12px 0 14px; }
.hero p { font-size: 16.5px; color: var(--muted); }
.stats { display: flex; gap: 24px; margin-top: auto; padding-top: 26px; }
.stats b { display: block; font-size: 27px; letter-spacing: -.03em; line-height: 1.15; }
.stats span { font-size: 14px; color: var(--muted); }
.share { margin-top: 24px; }
.share .g { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; font-size: 15px; font-weight: 500; }
.share b { font-size: 36px; letter-spacing: -.04em; line-height: 1.1; }
.share .t { display: flex; height: 44px; border-radius: 12px; overflow: hidden; background: rgba(255,255,255,.16); margin-top: 8px; }
.share .f { background: linear-gradient(90deg, #E58A12, #FFC457); border-radius: 12px; }

.two { grid-template-columns: 1.5fr 1fr; }
.side { grid-template-columns: 1fr 1.25fr; }
.ways { display: grid; gap: 16px; margin-top: 20px; }
.ways .g { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; font-size: 15px; font-weight: 500; }
.ways b { font-size: 25px; letter-spacing: -.03em; }
.ways .t { height: 10px; border-radius: 5px; margin-top: 5px; background: rgba(255,255,255,.14); }
.ways .f { height: 100%; border-radius: 5px; background: linear-gradient(90deg, #A79BE0, #D6D0F5); }
.ways .hl .f { background: linear-gradient(90deg, #E58A12, #FFC457); }

.trend { display: grid; grid-template-columns: 1fr 128px; margin-top: 18px; }
.trend .plot { position: relative; height: 210px; border-bottom: 1px solid var(--line); }
.trend svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }
.trend path { fill: none; stroke-width: 3.5; stroke-linejoin: round; stroke-linecap: round; vector-effect: non-scaling-stroke; }
.trend .ends { position: relative; }
.trend .ends div { position: absolute; left: 12px; transform: translateY(-50%); font-size: 14px; line-height: 1.2; white-space: nowrap; }
.trend .ends b { display: block; font-size: 18px; }
.trend .start { position: absolute; left: 0; font-size: 14px; font-weight: 600; color: var(--muted); }
.axis { display: flex; justify-content: space-between; font-size: 13.5px; color: var(--muted); margin: 7px 128px 0 0; }

.grid { display: grid; gap: 9px; margin-top: 16px; }
.grid .r { display: grid; grid-template-columns: 174px 1fr 1fr; gap: 12px; align-items: center; font-size: 14.5px; }
.grid .h { font-size: 13.5px; color: var(--muted); align-items: end; line-height: 1.25; }
.cell { display: grid; grid-template-columns: 1fr 42px; gap: 8px; align-items: center; }
.cell .t { height: 12px; border-radius: 6px; background: var(--track); }
.cell .f { height: 100%; border-radius: 6px; background: linear-gradient(90deg, var(--bar), var(--bar-2)); }
.cell b { text-align: right; }
.london .f { background: linear-gradient(90deg, var(--accent), var(--accent-2)); }
.london > span { font-weight: 700; }

.cols { display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; gap: 3px; align-items: end; height: 236px; margin-top: 42px; }
.cols i { display: block; border-radius: 3px 3px 0 0; background: linear-gradient(#A79BE0, #8073C4); position: relative; }
.cols i.hl { background: #FFFFFF; }
.cols em { position: absolute; bottom: calc(100% + 5px); font-style: normal; font-size: 14px; font-weight: 700; white-space: nowrap; left: 50%; transform: translateX(-50%); }
.cols i:last-child em { left: auto; right: 0; transform: none; }
.years { display: flex; justify-content: space-between; font-size: 13.5px; color: #D5CFEA; border-top: 1px solid rgba(255,255,255,.2); padding-top: 6px; }

.rank { display: grid; gap: 8px; margin-top: 18px; }
.rank .r { display: grid; grid-template-columns: 128px 1fr 30px; gap: 12px; align-items: center; font-size: 15px; }
.rank .t { height: 12px; border-radius: 6px; background: var(--track); }
.rank .f { height: 100%; border-radius: 6px; background: linear-gradient(90deg, var(--accent), var(--accent-2)); }
.rank .out .f { background: linear-gradient(90deg, var(--bar), var(--bar-2)); }
.rank .out span { font-weight: 700; }
.rank b { text-align: right; }
.legend { display: flex; flex-wrap: wrap; gap: 4px 20px; font-size: 14px; color: var(--muted); margin-top: 10px; }
.legend span { display: flex; align-items: center; gap: 7px; }
.legend i { width: 18px; height: 10px; border-radius: 4px; background: var(--bar); }
.legend i.a { background: var(--accent); }

.phone .panel { padding: 12px; gap: 12px; border-radius: 22px; }
.phone .card { padding: 20px 18px; }
.phone h2 { font-size: 20px; }
.phone .sub, .phone .note, .phone .legend { font-size: 15.5px; }
.phone .hero, .phone .two, .phone .side { grid-template-columns: 1fr; }
.phone .hero .copy { padding: 14px 10px 6px; }
.phone .hero h1 { font-size: 32px; }
.phone .hero .kick, .phone .hero p { font-size: 16.5px; }
.phone .stats { gap: 12px; justify-content: space-between; padding-top: 20px; }
.phone .stats b { font-size: 24px; }
.phone .stats span { font-size: 14.5px; }
.phone .share .g, .phone .ways .g, .phone .rank .r { font-size: 16px; }
.phone .trend { grid-template-columns: 1fr 112px; }
.phone .axis { margin-right: 112px; }
.phone .axis, .phone .grid .h, .phone .years, .phone .cols em, .phone .trend .ends div, .phone .trend .start { font-size: 14.5px; }
.phone .grid .r { grid-template-columns: 1fr 1fr; gap: 3px 16px; font-size: 15.5px; }
.phone .grid .r > span:first-child { grid-column: 1 / -1; }
.phone .grid .h > span:first-child { display: none; }
.phone .grid { gap: 11px; }
.phone .cols { height: 180px; }
.phone .trend .plot { height: 235px; }
"""


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA / f"{name}.csv")


def published() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Published homelessness totals for England and for London, by quarter."""
    d = load("fact_homelessness_published").set_index("quarter_end").sort_index()
    return d[d["region_code"] == ENGLAND], d[d["region_code"] == LONDON]


def pressure_index(year: str = "2025-03-31") -> pd.DataFrame:
    """The dashboard's Pressure Index for the year to March 2025: the average of three percentile ranks."""
    d, h, lettings = load("dim_local_authority"), load("fact_homelessness"), load("fact_lettings")
    h = h[(h["quarter_end"] > "2024-03-31") & (h["quarter_end"] <= year)]
    last = h[h["quarter_end"] == year].set_index("la_code")
    duties = h.assign(n=h["owed_prevention_duty"] + h["owed_relief_duty"]).groupby("la_code")["n"].sum(min_count=4)
    homes = d["households_000_latest"]
    d["ta"] = d["la_code"].map(last["households_in_ta"] / last["households_area_000"])
    d["duty"] = d["la_code"].map(duties) / homes
    d["let"] = d["la_code"].map(lettings[lettings["year_end"] == year].groupby("la_code")["lettings"].sum()) / homes
    d = d.dropna(subset=["ta", "duty", "let"]).copy()
    ranks = [d["ta"].rank(method="min"), d["duty"].rank(method="min"), (-d["let"]).rank(method="min")]
    d["index"] = sum((r - 1) / (len(d) - 1) for r in ranks) / 3 * 100
    return d.sort_values("index", ascending=False)


# ---------------------------------------------------------------------- figures
def hero() -> str:
    england, london = (d.iloc[-1] for d in published())
    homes = london["households_area_000"] / england["households_area_000"] * 100
    ta = london["households_in_ta"] / england["households_in_ta"] * 100
    bars = "".join(
        f'<div class="share"><div class="g"><span>{label}</span><b>{v:.0f}%</b></div>'
        f'<div class="t"><div class="f" style="width:{v:.1f}%"></div></div></div>'
        for label, v in (("of all households", homes), ("of those in temporary accommodation", ta))
    )
    return f"""<div class="panel hero"><div class="copy"><div class="kick">Homelessness in England, March 2026</div>
      <h1>London has over half of England's households in temporary accommodation</h1>
      <p>But outside London, the number has more than doubled since 2019.</p>
      <div class="stats"><div><b>{england["households_in_ta"]:,.0f}</b><span>households</span></div>
        <div><b>{england["children_in_ta"]:,.0f}</b><span>children</span></div>
        <div><b>{len(load("dim_local_authority"))}</b><span>council areas</span></div></div></div>
      <div class="card ink"><h2>London's share of England</h2><div class="sub">At the end of March 2026</div>{bars}</div></div>"""


def growth() -> str:
    england, london = published()
    series = {"London": london["households_in_ta"], "Rest of England": england["households_in_ta"] - london["households_in_ta"]}
    top = 80_000
    paths = ends = starts = ""
    for name, s in series.items():
        colour = "var(--accent)" if name == "London" else "var(--bar)"
        points = " L".join(f"{i / (len(s) - 1) * 100:.2f} {100 - v / top * 100:.2f}" for i, v in enumerate(s))
        paths += f'<path d="M{points}" stroke="{colour}"/>'
        ends += f'<div style="top:{100 - s.iloc[-1] / top * 100:.1f}%"><b>{s.iloc[-1]:,.0f}</b>{name}</div>'
        starts += f'<span class="start" style="top:calc({100 - s.iloc[0] / top * 100:.1f}% + 9px)">{s.iloc[0]:,.0f}</span>'
    change = {k: (s.iloc[-1] / s.iloc[0] - 1) * 100 for k, s in series.items()}
    total = england["households_in_ta"]
    change["England"] = (total.iloc[-1] / total.iloc[0] - 1) * 100
    biggest = max(change.values())
    bars = "".join(
        f'<div class="{"hl" if k == "London" else ""}"><div class="g"><span>{k}</span><b>+{v:.0f}%</b></div>'
        f'<div class="t"><div class="f" style="width:{v / biggest * 100:.0f}%"></div></div></div>'
        for k, v in change.items()
    )
    return f"""<div class="panel two"><div class="card"><h2>The rest of England is catching up with London</h2>
      <div class="sub">Households in temporary accommodation at the end of each quarter</div>
      <div class="trend"><div class="plot"><svg viewBox="0 0 100 100" preserveAspectRatio="none">{paths}</svg>{starts}<span class="start" style="top:calc(100% - 22px)">0</span></div>
      <div class="ends">{ends}</div></div><div class="axis"><span>Sep 2019</span><span>Mar 2026</span></div></div>
      <div class="card ink"><h2>It's growing over three times as fast outside London</h2>
      <div class="sub">Change since September 2019</div><div class="ways">{bars}</div></div></div>"""


def supply() -> str:
    d = load("fact_relets_2025").merge(load("dim_local_authority"), on="la_code")
    g = d.groupby("region_name")[["social_stock_1_april", "relets", "households_000_latest"]].sum()
    g["homes"] = g["social_stock_1_april"] / g["households_000_latest"]
    g["rate"] = g["relets"] / g["social_stock_1_april"] * 100
    rows = "".join(
        f'<div class="r {"london" if name == "London" else ""}"><span>{name}</span>'
        f'<div class="cell"><div class="t"><div class="f" style="width:{r["homes"] / g["homes"].max() * 100:.0f}%"></div></div><b>{r["homes"]:.0f}</b></div>'
        f'<div class="cell"><div class="t"><div class="f" style="width:{r["rate"] / g["rate"].max() * 100:.0f}%"></div></div><b>{r["rate"]:.1f}%</b></div></div>'
        for name, r in g.sort_values("homes", ascending=False).iterrows()
    )
    years = load("fact_lettings").groupby("year_end")["lettings"].sum()
    peak = years.idxmax()
    cols = "".join(
        f'<i class="{"hl" if y in (peak, years.index[-1]) else ""}" style="height:{v / years.max() * 100:.1f}%">'
        + (f"<em>{'2013/14: ' if y == peak else ''}{round(v, -3):,.0f}</em>" if y in (peak, years.index[-1]) else "") + "</i>"
        for y, v in years.items()
    )
    return f"""<div class="panel two"><div class="card"><h2>London has the most social homes per household, but few come up to let</h2>
      <div class="grid"><div class="r h"><span></span><span>Social homes per 1,000 households</span><span>% re-let in 2024/25</span></div>{rows}</div></div>
      <div class="card ink"><h2>New lettings are a third below their peak</h2>
      <div class="sub">New social lettings each year, adding up council figures</div><div class="cols">{cols}</div>
      <div class="years"><span>2009/10</span><span>2024/25</span></div></div></div>"""


def pressure() -> str:
    d = pressure_index()
    top = d[d["index"].round() >= d["index"].round().iloc[10]]
    rows = "".join(
        f'<div class="r {"" if r["is_london"] else "out"}"><span>{r["la_name"]}</span>'
        f'<div class="t"><div class="f" style="width:{r["index"]:.1f}%"></div></div><b>{r["index"]:.0f}</b></div>'
        for _, r in top.iterrows()
    )
    two = d.set_index("la_name").loc[["Newham", "Luton"]]
    bars = "".join(
        f'<div class="{"hl" if name == "Newham" else ""}"><div class="g"><span>{name}<br><span class="sub">Scores {r["index"]:.0f}</span></span>'
        f'<b>{r["ta"]:.0f}</b></div><div class="t"><div class="f" style="width:{r["ta"] / two["ta"].max() * 100:.0f}%"></div></div></div>'
        for name, r in two.iterrows()
    )
    return f"""<div class="panel two"><div class="card"><h2>{top["is_london"].sum()} of the {len(top)} highest-pressure areas are in London</h2>
      <div class="sub">Pressure score out of 100, for 2024/25</div><div class="legend"><span><i class="a"></i>London</span><span><i></i>Outside London</span></div>
      <div class="rank">{rows}</div></div>
      <div class="card ink"><h2>The score ranks councils, it doesn't measure the gap</h2>
      <div class="sub">Households in temporary accommodation per 1,000, March 2025</div><div class="ways">{bars}</div>
      <div class="note">It covers the {len(d)} councils with complete returns. {296 - len(d)} are left out, including Lambeth and Southwark.</div></div></div>"""


# ---------------------------------------------------------------------- rendering
def browser() -> str:
    """Path to Edge or Chrome."""
    folders = [os.environ.get(k, "") for k in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA")]
    for app in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe"):
        for folder in folders:
            if folder and (Path(folder) / app).exists():
                return str(Path(folder) / app)
    found = next(filter(None, map(shutil.which, ("msedge", "google-chrome", "chromium", "chrome"))), None)
    if not found:
        sys.exit("Edge or Chrome is needed to draw the README images.")
    return found


def wait_for_image(path: Path, seconds: int = 60) -> Image.Image:
    """Edge on Windows returns before its background process has saved the screenshot, so wait for a complete file."""
    deadline = time.monotonic() + seconds
    while True:
        try:
            return Image.open(path).convert("RGBA")
        except OSError:  # not there yet, or only partly written
            if time.monotonic() > deadline:
                raise
            time.sleep(0.2)


def render(app: str, html: str, theme: str, size: str, out: Path) -> None:
    """Screenshot the page at double resolution on a transparent background, then trim the empty space."""
    page = (
        f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>'
        f'<body class="{theme} {size}" style="--w:{WIDTH[size]}px">{html}</body>'
    )
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        source, shot = Path(tmp) / "page.html", Path(tmp) / "shot.png"
        source.write_text(page, encoding="utf-8")
        subprocess.run(
            [app, "--headless=new", "--hide-scrollbars", "--no-first-run", f"--user-data-dir={tmp}/profile",
             "--force-device-scale-factor=2", "--window-size=1000,1400", "--default-background-color=00000000",
             "--virtual-time-budget=8000", f"--screenshot={shot}", source.as_uri()],
            check=True, capture_output=True, timeout=90,
        )  # fmt: skip
        image = wait_for_image(shot)
        image = image.crop(image.getbbox())
        assert image.width == 2 * WIDTH[size], f"{out.name} is {image.width}px wide, expected {2 * WIDTH[size]}"
        image.save(out, optimize=True)  # full colour, so the soft backgrounds stay smooth
        print(f"{out.relative_to(ROOT)}  {image.width}x{image.height}  {out.stat().st_size / 1024:.0f} KB")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    app = browser()
    for figure in (hero, growth, supply, pressure):
        for size in WIDTH:
            for theme in ("light", "dark"):
                render(app, figure(), theme, size, OUT / f"{figure.__name__}-{size}-{theme}.png")


if __name__ == "__main__":
    main()
