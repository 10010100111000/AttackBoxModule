#!/usr/bin/env python3
"""HTTP behavior checks for the original Topology virtual hosts."""
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import base64

BASE = os.environ.get("TARGET_URL", "http://127.0.0.1:18080").rstrip("/")
def get(path, host, headers=None):
    values = {"Host": host}
    values.update(headers or {})
    try:
        with urlopen(Request(BASE + path, headers=values), timeout=15) as response:
            return response.status, dict(response.headers.items()), response.read()
    except HTTPError as error:
        return error.code, dict(error.headers.items()), error.read()

status, _, page = get("/", "topology.ttp")
assert status == 200 and b"Topology Group" in page
assert b"Welcome to Topology!" in page
assert b"lklein@topology.ttp" in page and b"+1-202-555-0143" in page
assert b"Prof. Lilian Klein" in page and b"Tuesdays and Thursdays" in page
assert b"W2 0-070" in page
assert b"Professor Lilian Klein, PhD" in page
assert b"Vajramani Daisley, PhD" in page
assert b"Derek Abrahams, BEng" in page
assert all(name in page for name in (b"PHPMyRefDB", b"TopoMisk", b"PlotoTopo", b"LaTeX Equation Generator"))
assert b"latex.topology.ttp/equation.php" in page
assert b"/css/w3.css" in page
assert all(name in page for name in (
    b"Knot invariants", b"Braid theory", b"Manifold decomposition", b"Three-Manifolds",
    b"University departments", b"Mathematics", b"Biology", b"Chemistry", b"Physics",
    b"Anthropology", b"Psychology", b"Publications (2020 - now)", b"Courses",
))
assert all(title in page for title in (
    b"Measurability Methods in Non-Linear Measure Theory",
    b"Some Convergence Results for Analytically Euclidean, Analytically Thompson Algebras",
    b"On Computational Group Theory",
    b"Some Ellipticity Results For Singular Paths",
))
assert b"Please contact Prof. Klein for papers published before 2020." in page
assert b"BibTeX reference list will be provided soon." in page
assert b"currently on sabbatical leave" in page
assert b"Department of Mathematics home page" in page
assert b"Powered by" in page and b"w3.css" in page
assert b"/assets/site.css" not in page

for image_name in (
    "miskatonic-seal.svg",
    "lilian-klein.svg",
    "vajramani-daisley.svg",
    "derek-abrahams.svg",
):
    status, headers, image = get("/images/" + image_name, "topology.ttp")
    assert status == 200 and headers.get("Content-Type", "").startswith("image/svg+xml")
    assert b"<svg " in image and b"<title" in image

status, headers, w3css = get("/css/w3.css", "topology.ttp")
assert status == 200 and headers.get("Content-Type", "").startswith("text/css")
assert len(w3css) == 23427 and b"W3.CSS 4.15" in w3css

status, _, listing = get("/", "latex.topology.ttp")
assert status == 200 and b"Index of /" in listing
assert all(name in listing for name in (b"header.tex", b"demo/", b"tempfiles/", b"equation.php"))

status, _, equation_page = get("/equation.php", "latex.topology.ttp")
assert status == 200 and b"LaTeX Equation Generator" in equation_page
assert b"\\frac{x+5}{y-3}" in equation_page and b"\\\\frac{x+5}{y-3}" not in equation_page
assert b"\\alpha \\beta \\gamma" in equation_page and b"\\\\alpha" not in equation_page
assert b"\\sum_{n=1}^\\infty" in equation_page and b"\\sqrt[n]{1+x}" in equation_page

status, _, demo = get("/demo/", "latex.topology.ttp")
assert status == 200 and all(name in demo for name in (b"fraction.png", b"greek.png", b"summ.png", b"sqrt.png"))
status, headers, image = get("/demo/fraction.png", "latex.topology.ttp")
assert status == 200 and headers.get("Content-Type", "").startswith("image/png")
assert image.startswith(b"\x89PNG\r\n\x1a\n")

status, _, stats = get("/", "stats.topology.ttp")
expected_stats = b'<center>\n\t<p><img src="files/network.png" /></p>\n\t<p>---</p>\n\t<p><img src="files/load.png" /></p>\n</center>\n'
assert status == 200 and stats == expected_stats, "stats homepage must match the captured 108-byte original HTML"
status, _, directory = get("/files/", "stats.topology.ttp")
assert status == 200 and b"Index of /files" in directory
assert b"load.png" in directory and b"network.png" in directory
status, headers, load = get("/files/load.png", "stats.topology.ttp")
assert status == 200 and headers.get("Content-Type", "").startswith("image/png")
assert load.startswith(b"\x89PNG\r\n\x1a\n")
status, _, network = get("/files/network.png", "stats.topology.ttp")
assert status == 200 and len(network) == 0, "original network graph should remain a zero-byte file"

status, headers, _ = get("/", "dev.topology.ttp")
assert status == 401
assert "Under construction" in headers.get("WWW-Authenticate", "")
status, _, _ = get("/verification.txt", "dev.topology.ttp")
assert status == 401, "The Web Flag must remain protected by the dev virtual host Basic Auth"
auth = "Basic " + base64.b64encode(b"vdaisley:calculus20").decode("ascii")
status, _, dev = get("/", "dev.topology.ttp", {"Authorization": auth})
assert status == 200 and b"Klein&amp;Daisley TopSoft." in dev
assert b"Software for your mathematical needs." in dev
assert b"We work at the Department of Mathematics at Miskatonic University" in dev
assert all(name in dev for name in (b"LaTeX Equation Generator", b"Coming soon", b"PHPMyRefDB"))
assert all(skill in dev for skill in (
    b"Python", b"Fortran", b"LaTeX", b"HTML", b"JavaScript", b"PHP", b"Gnuplot", b"Git", b"GNU Octave",
))
assert b"cleanfolio-minimal created by Raj Shekhar" in dev
assert b"Vajramani Daisley" not in dev and b"TopoMisk" not in dev and b"PlotoTopo" not in dev
status, _, css = get("/styles.css", "dev.topology.ttp", {"Authorization": auth})
assert status == 200 and b".about__name" in css
status, _, script = get("/script.js", "dev.topology.ttp", {"Authorization": auth})
assert status == 200 and b"portfolio-theme" in script and b"btnHamburger" in script
status, _, license_text = get("/LICENSE", "dev.topology.ttp", {"Authorization": auth})
assert status == 200 and b"MIT License" in license_text
print("Topology HTTP fidelity: original homepage content, all four vhosts, directory indexes, graph artifacts and Basic Auth realm PASS")
