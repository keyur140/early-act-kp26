# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Typeset a paper written in Markdown as a plain academic PDF (serif text, numbered pages, ruled tables).

usage: python tools/make_paper_pdf.py docs/STAGE_A_PAPER.md docs/Stage_A_Paper.pdf

Pandoc turns the Markdown into one HTML page (pictures embedded), and headless Chromium (Playwright for Node) prints it
to A4. The colourful project PDFs are made by tools/make_docs_pdfs.py; this tool is for papers sent to journals or
preprint servers, which expect a sober layout. Outside the code fingerprint.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

CSS = r"""
@page { size: A4; margin: 22mm 20mm 22mm 20mm; }
html { font-family: "Liberation Serif", "Times New Roman", serif; font-size: 10.5pt; line-height: 1.42; color: #111; }
body { margin: 0; }
h1 { font-size: 17pt; line-height: 1.25; text-align: center; margin: 0 0 10pt 0; color: #0f3d73; }
h1 + p { text-align: center; }
h2 { font-size: 12.5pt; margin: 16pt 0 6pt 0; page-break-after: avoid; color: #0f3d73; border-bottom: 1.2pt solid #257de0; padding-bottom: 2pt; }
h3 { font-size: 11pt; font-style: italic; font-weight: bold; margin: 12pt 0 4pt 0; page-break-after: avoid; color: #1a5fa8; }
p { margin: 0 0 7pt 0; text-align: left; hyphens: auto; }
a { color: #1a4d8f; text-decoration: none; overflow-wrap: anywhere; }
code { font-family: "Liberation Mono", monospace; font-size: 8.3pt; word-break: break-all; background: #eef4fb; padding: 0 1.5pt; border-radius: 2pt; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 10pt 0; font-size: 8.3pt; line-height: 1.25;
        border-top: 1.2pt solid #111; border-bottom: 1.2pt solid #111; page-break-inside: auto; }
thead th { border-bottom: 0.7pt solid #111; text-align: left; padding: 3pt 4pt; font-weight: bold; background: #dbe9f8; color: #0f3d73; }
td { padding: 2.2pt 4pt; vertical-align: top; }
tr { page-break-inside: avoid; }
tbody tr:nth-child(even) td { background: #f3f7fc; }
figure { margin: 8pt 0 2pt 0; text-align: center; page-break-inside: avoid; }
figure img { width: 92%; max-height: 215mm; object-fit: contain; }
figcaption { font-size: 8.8pt; text-align: left; margin-top: 3pt; line-height: 1.3; border-left: 2.5pt solid #f47230; padding-left: 5pt; }
#abstract-box { border-top: 0.8pt solid #111; border-bottom: 0.8pt solid #111; padding: 6pt 0; margin: 6pt 0 10pt 0; }
h2#abstract, h2#plain-language-summary { border-bottom: none; }
h2#abstract + p, h2#plain-language-summary + p, h2#plain-language-summary + p + p, h2#plain-language-summary + p + p + p { background: #f3f7fc; border-left: 3pt solid #257de0; padding: 6pt 8pt; }
"""

NODE = r"""
const { chromium } = require('playwright');
(async () => {
  const [html, pdf, foot] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + html, { waitUntil: 'load' });
  await p.pdf({ path: pdf, format: 'A4', printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: `<div style="width:100%;font-size:7.5pt;color:#555;font-family:serif;padding:0 20mm;display:flex;justify-content:space-between">
      <span>${foot}</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`,
    margin: { top: '20mm', bottom: '20mm', left: '20mm', right: '20mm' } });
  await b.close();
})();
"""


def main(src: Path, dst: Path) -> None:
    md = src.read_text(encoding="utf-8")
    if not md.strip():
        raise SystemExit(f"{src} is empty")
    with tempfile.TemporaryDirectory() as td:
        css, js, html = Path(td) / "paper.css", Path(td) / "print.js", Path(td) / "paper.html"
        css.write_text(CSS, encoding="utf-8")
        js.write_text(NODE, encoding="utf-8")
        title = md.splitlines()[0].lstrip("# ").strip()
        subprocess.run(["pandoc", str(src), "-f", "gfm", "-t", "html5", "--standalone", "--embed-resources",
                        "--resource-path", str(src.parent), "--css", str(css), "--metadata", f"pagetitle={title}",
                        "-o", str(html)], check=True)
        foot = "PATEL, K. S. (2026). EARLY-ACT KP26, Stage A. Preprint."
        subprocess.run(["node", str(js), str(html), str(dst.resolve()), foot], check=True,
                       env={**__import__("os").environ, "NODE_PATH": subprocess.run(["npm", "root", "-g"], capture_output=True,
                                                                                    text=True).stdout.strip()})
    print(json.dumps({"pdf": str(dst), "bytes": dst.stat().st_size}))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
