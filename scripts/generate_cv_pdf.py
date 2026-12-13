"""Generate docs/SDET_Andrei_Zayats.pdf from the CV Markdown sources."""

from pathlib import Path
import base64
import re
import subprocess
import tempfile

import markdown


ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
OUTPUT_PDF = DOCS_DIR / "SDET_Andrei_Zayats.pdf"
QR_CODE_PATH = ROOT / "qr-code" / "qr-code.png"
SITE_URL = "https://andrei-zayats.github.io/cv-sdet/"

EMOJI_REPLACEMENTS = {
    "📍 ": "**Location:** ",
    "📞 ": "**Phone:** ",
    "📧 ": "**Email:** ",
    "📄 ": "",
    "🔗 ": "",
    "🎯 ": "",
    "💡 ": "",
    "🛠️ ": "",
    "🌍 ": "",
    "🎓 ": "",
    "💼 ": "",
    "🧪 ": "",
    "📜 ": "",
}

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Andrei Zayats - SDET CV</title>
<style>
  @page {{
    size: A4;
    margin: 0.62cm 1.05cm;
  }}
  body {{
    font-family: "Noto Sans", "Liberation Sans", sans-serif;
    font-size: 8.15pt;
    line-height: 1.19;
    color: #1f2937;
    margin: 0;
  }}
  h1 {{
    font-size: 16pt;
    color: #00695c;
    margin: 0 0 4pt 0;
    border-bottom: 1.5pt solid #00796b;
    padding-bottom: 2.5pt;
  }}
  h1.section-break {{
    font-size: 13.5pt;
    margin: 0 0 4pt 0;
    page-break-before: always;
  }}
  h2.section-heading {{
    font-size: 10.2pt;
    color: #00695c;
    margin: 5pt 0 2pt 0;
    border-bottom: 0.75pt solid #cbd5e1;
    padding-bottom: 1.5pt;
  }}
  h2.job-heading {{
    font-size: 9.5pt;
    color: #0f172a;
    margin: 3pt 0 1pt 0;
  }}
  p {{
    margin: 0 0 2pt 0;
  }}
  ul {{
    margin: 1pt 0 2pt 0;
    padding-left: 13pt;
  }}
  li {{
    margin-bottom: 0.4pt;
  }}
  a {{
    color: #00796b;
    text-decoration: none;
  }}
  table.job-divider {{
    width: 100%;
    border-collapse: collapse;
    margin: 4pt 0 2pt 0;
  }}
  table.job-divider td {{
    border-top: 0.75pt solid #cbd5e1;
    font-size: 1pt;
    line-height: 1pt;
    padding: 0;
  }}
  .job-entry {{
    margin-bottom: 1pt;
  }}
  table.contact-table {{
    width: 100%;
    border-collapse: collapse;
    margin: 0 0 2pt 0;
  }}
  td.contact-info {{
    width: 84%;
    vertical-align: top;
    padding: 0;
  }}
  td.contact-info p {{
    margin: 0;
  }}
  td.contact-qr {{
    width: 16%;
    vertical-align: top;
    text-align: center;
    padding: 0 0 0 8pt;
  }}
  td.contact-qr img {{
    display: block;
    margin: 0 auto 1.5pt auto;
  }}
  .qr-caption {{
    font-size: 6.8pt;
    color: #475569;
  }}
</style>
</head>
<body>
{body}
</body>
</html>
"""


def clean_markdown(text: str) -> str:
    """Strip download button and emoji icons that do not render cleanly in PDF."""
    lines = []
    for line in text.splitlines():
        if "SDET_Andrei_Zayats.pdf" in line and ".md-button" in line:
            continue
        for emoji, replacement in EMOJI_REPLACEMENTS.items():
            line = line.replace(emoji, replacement)
        lines.append(line)
    return "\n".join(lines)


def prepare_index_html(index_md: str) -> str:
    """Convert index.md into HTML with full contact URLs and QR code for print/PDF."""
    cleaned = clean_markdown(index_md)
    cleaned = re.sub(
        r"\[LinkedIn\]\((https://[^)]+)\)",
        r"**LinkedIn:** [\1](\1)",
        cleaned,
    )
    cleaned = re.sub(
        r"\[GitHub\]\((https://[^)]+)\)",
        rf"**GitHub:** [\1](\1)  \n**Website:** [{SITE_URL}]({SITE_URL})",
        cleaned,
    )
    html = markdown.markdown(cleaned, extensions=["sane_lists"])
    html = html.replace("<h2>", '<h2 class="section-heading">')

    if QR_CODE_PATH.is_file():
        qr_b64 = base64.b64encode(QR_CODE_PATH.read_bytes()).decode("ascii")
        qr_cell = (
            f'<td class="contact-qr" width="18%" align="right">'
            f'<table cellpadding="0" cellspacing="0" border="0" align="right"><tr><td align="center">'
            f'<img src="data:image/png;base64,{qr_b64}" alt="CV Website QR Code" width="84" height="84">'
            f'<div class="qr-caption">Online CV</div>'
            f"</td></tr></table>"
            f"</td>"
        )
        html = re.sub(
            r"(</h1>\s*)(<p>.*?</p>)",
            rf'\1<table class="contact-table" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td class="contact-info" width="82%">\2</td>{qr_cell}</tr></table>',
            html,
            count=1,
            flags=re.DOTALL,
        )

    return html


def prepare_experience_html(exp_md: str) -> str:
    """Convert experience.md into HTML with grouped job blocks."""
    cleaned = clean_markdown(exp_md)
    parts = [part.strip() for part in cleaned.split("\n---\n") if part.strip()]

    header_html = ""
    job_blocks = []
    for index, part in enumerate(parts):
        html = markdown.markdown(part, extensions=["sane_lists"])
        html = html.replace("<h2>", '<h2 class="job-heading">')
        if index == 0 and html.startswith("<h1>"):
            heading, _, rest = html.partition("</h1>")
            header_html = heading.replace("<h1>", '<h1 class="section-break">') + "</h1>"
            if rest.strip():
                job_blocks.append(f'<div class="job-entry">{rest}</div>')
        else:
            job_blocks.append(f'<div class="job-entry">{html}</div>')

    divider = '<table class="job-divider" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td>&nbsp;</td></tr></table>'
    return header_html + "\n" + f"\n{divider}\n".join(job_blocks)


def prepare_about_html(about_md: str) -> str:
    """Convert about.md into HTML."""
    cleaned = clean_markdown(about_md)
    html = markdown.markdown(cleaned, extensions=["sane_lists"])
    return html.replace("<h2>", '<h2 class="section-heading">')


def build_pdf() -> None:
    """Render HTML from CV Markdown files and convert to PDF via LibreOffice."""
    index_html = prepare_index_html((DOCS_DIR / "index.md").read_text(encoding="utf-8"))
    exp_html = prepare_experience_html((DOCS_DIR / "experience.md").read_text(encoding="utf-8"))
    about_html = prepare_about_html((DOCS_DIR / "about.md").read_text(encoding="utf-8"))

    full_html = HTML_TEMPLATE.format(body=f"{index_html}\n{exp_html}\n{about_html}")

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        html_path = tmp_path / "SDET_Andrei_Zayats.html"
        profile_dir = tmp_path / "lo_profile"
        html_path.write_text(full_html, encoding="utf-8")

        subprocess.run(
            [
                "libreoffice",
                f"-env:UserInstallation=file://{profile_dir}",
                "--headless",
                "--convert-to",
                "pdf",
                str(html_path),
                "--outdir",
                str(DOCS_DIR),
            ],
            check=True,
        )


if __name__ == "__main__":
    build_pdf()
    print(f"Generated {OUTPUT_PDF}")
