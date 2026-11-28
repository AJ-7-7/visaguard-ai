"""Produce editable RTF and a browser rendition from the academic Markdown master."""

import re
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "docs/academic"


def plain(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", text)
    return text.replace("**", "").replace("`", "").strip()


def rtf_escape(text: str) -> str:
    out = []
    for ch in text:
        if ch in "\\{}":
            out.append("\\" + ch)
        elif ord(ch) > 127:
            n = ord(ch)
            out.append(f"\\u{n if n < 32768 else n - 65536}?")
        else:
            out.append(ch)
    return "".join(out)


def main():
    source = (FOLDER / "planning-worksheet.md").read_text("utf-8")
    document = [
        r"{\rtf1\ansi\deff0{\fonttbl{\f0 Calibri;}}\paperw12240\paperh15840\margl1080\margr1080\margt1080\margb1080\widowctrl\f0\fs22"
    ]
    headers = []
    for line in source.splitlines():
        if not line.strip():
            headers = []
            continue
        if line.startswith("|"):
            cells = [plain(cell) for cell in line.strip().strip("|").split("|")]
            if all(set(cell) <= {"-", ":", " "} for cell in cells):
                continue
            if not headers:
                headers = cells
                continue
            document.append(r"\pard\sb160\sa80\b " + rtf_escape(cells[0]) + r"\b0\par")
            for label, value in zip(headers[1:], cells[1:], strict=True):
                document.append(
                    r"\pard\sa80\b " + rtf_escape(label) + r"\b0 : " + rtf_escape(value) + r"\par"
                )
            continue
        headers = []
        if line.startswith("# "):
            document.append(
                r"\pard\sb0\sa240\keepn\b\fs44 " + rtf_escape(plain(line[2:])) + r"\b0\fs22\par"
            )
        elif line.startswith("## "):
            document.append(
                r"\pard\sb240\sa160\keepn\b\fs30 " + rtf_escape(plain(line[3:])) + r"\b0\fs22\par"
            )
        else:
            document.append(r"\pard\sa140\sl276\slmult1 " + rtf_escape(plain(line)) + r"\par")
    document.append("}")
    (FOLDER / "planning-worksheet.rtf").write_text("\n".join(document), encoding="ascii")
    body = MarkdownIt("commonmark").enable("table").render(source)
    style = """
    body{font-family:Arial,sans-serif;max-width:1080px;margin:48px auto;padding:0 40px;color:#182b3b;font-size:16px;line-height:1.6}
    h1,h2,h3{color:#000;line-height:1.2}h1{font-size:34px}h2{font-size:24px;margin-top:40px}
    table{width:100%;border-collapse:collapse;font-size:14px;margin:24px 0}th{background:#10283f;color:white}
    th,td{padding:12px;border:1px solid #d9d9d9;vertical-align:middle;text-align:left}tr:nth-child(even){background:#f3f6f8}
    a{color:#075e70}p{margin:16px 0}li{margin:8px 0}@media print{body{margin:0;padding:0;font-size:11pt}h2{break-after:avoid}tr{break-inside:avoid}}
    """
    (FOLDER / "planning-worksheet.html").write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>VisaGuard AI Planning Worksheet</title><style>{style}</style></head><body>{body}</body></html>",
        encoding="utf-8",
    )
    print("Created editable RTF and HTML worksheet from the six-section Markdown master.")


if __name__ == "__main__":
    main()
