#!/usr/bin/env python3
"""Static checks for the restored Topology website content.

These checks cover page content only. They do not emulate a browser,
assert responsive behavior, or run the player-path E2E chain.
"""
from pathlib import Path
import re

ROOT = Path.cwd()
MAIN = (ROOT / "labs/topology/app/main/index.html").read_text(encoding="utf-8")
DEV = (ROOT / "labs/topology/app/dev/index.html").read_text(encoding="utf-8")

for value in (
    "Miskatonic University | Topology Group",
    "Welcome to Topology!",
    "Knot invariants",
    "Braid theory",
    "Manifold decomposition",
    "Three-Manifolds",
    "University departments",
    "Mathematics",
    "Biology",
    "Chemistry",
    "Physics",
    "Anthropology",
    "Psychology",
    "Professor Lilian Klein, PhD",
    "Vajramani Daisley, PhD",
    "Derek Abrahams, BEng",
    "LaTeX Equation Generator",
    "PHPMyRefDB",
    "TopoMisk",
    "PlotoTopo",
    "Publications (2020 - now)",
    "Measurability Methods in Non-Linear Measure Theory",
    "Some Convergence Results for Analytically Euclidean, Analytically Thompson Algebras",
    "On Computational Group Theory",
    "Some Ellipticity Results For Singular Paths",
    "Please contact Prof. Klein for papers published before 2020.",
    "BibTeX reference list will be provided soon.",
    "Courses",
    "currently on sabbatical leave",
    "Department of Mathematics home page",
    "Powered by",
    "w3.css",
):
    assert value in MAIN, f"Homepage content missing: {value}"

assert MAIN.count("<li>L. Klein,") == 4, "Expected four publication entries"
assert 'href="http://latex.topology.ttp/equation.php"' in MAIN

ASSET_DIR = ROOT / "labs/topology/app/main/images"
ASSETS = {
    "miskatonic-seal.svg": "Miskatonic University academic seal",
    "lilian-klein.svg": "Illustration of Professor Lilian Klein",
    "vajramani-daisley.svg": "Illustration of Vajramani Daisley",
    "derek-abrahams.svg": "Illustration of Derek Abrahams",
}
for filename, title in ASSETS.items():
    asset = ASSET_DIR / filename
    assert asset.is_file(), f"Missing local replacement artwork: {filename}"
    svg = asset.read_text(encoding="utf-8")
    assert "<svg " in svg and title in svg, f"Invalid or mislabeled SVG asset: {filename}"
    assert filename in MAIN, f"Homepage does not use local asset: {filename}"
assert "not recovered" not in MAIN, "A temporary portrait placeholder remains"

for value in (
    "<title>Klein&amp;Daisley TopSoft.</title>",
    "Klein&amp;Daisley TopSoft.",
    "Software for your mathematical needs.",
    "We work at the Department of Mathematics at Miskatonic University",
    "LaTeX Equation Generator",
    "Coming soon",
    "PHPMyRefDB",
    "The next great computer algebra system?",
    "Currently under development!",
    "Python",
    "Fortran",
    "LaTeX",
    "HTML",
    "JavaScript",
    "PHP",
    "Gnuplot",
    "Git",
    "GNU Octave",
    "mailto:vdaisley@topology.ttp",
    "cleanfolio-minimal created by Raj Shekhar",
    'href="styles.css"',
    'src="./script.js"',
):
    assert value in DEV, f"Dev portfolio content missing: {value}"

assert DEV.count('<div class="project">') == 3, "Expected three original project cards"
assert len(re.findall(r'<li class="skills__list-item btn btn--plain">', DEV)) == 9, "Expected nine original skills"
assert "TopoMisk" not in DEV and "PlotoTopo" not in DEV, "Old homepage project list leaked into dev portfolio"

print("Topology static website content: PASS")
