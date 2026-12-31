"""Render the short, fixed-page Markdown study guide with ReportLab."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

HERE = Path(__file__).resolve().parent
INK, TEAL, LIGHT = "#172E45", "#006A68", "#EDF5F5"
body = ParagraphStyle("body", fontName="Times-Roman", fontSize=13,
                      leading=17, textColor=INK)


def render(c, page, number, count):
    title, content = page.strip().split("\n", 1)
    key = f"page-{number}"
    c.bookmarkPage(key)
    c.addOutlineEntry(title, key)

    def label(x, y, text, size, color=INK, font="Helvetica-Bold"):
        c.setFont(font, size)
        c.setFillColor(color)
        c.drawString(x, y, text)

    label(50, 805, "BUILDING AN LLM FROM SCRATCH    /    06", 10, TEAL)
    label(385, 805, "PyTorch and mini-batches", 10, TEAL)
    label(50, 755, title, 25)
    y = 733
    for block in content.strip("\n").split("\n\n"):
        if block.startswith("### "):
            y -= 20
            label(50, y, block[4:], 15, TEAL)
            y -= 9
        elif block.startswith("    "):
            lines = [line[4:] for line in block.splitlines()]
            height = 16 * len(lines) + 18
            c.setFillColor(LIGHT)
            c.roundRect(50, y - height, 495, height, 5, stroke=0, fill=1)
            for i, line in enumerate(lines):
                assert c.stringWidth(line, "Courier", 11.0) < 467
                label(64, y - 20 - 16 * i, line, 11.0, INK, "Courier")
            y -= height + 12
        else:
            text = escape(block)
            if "https://" in block:
                url = block[block.index("https://"):]
                text = text.replace(url, f'<link href="{url}" color="{TEAL}">{url}</link>')
            paragraph = Paragraph(text, body)
            _, height = paragraph.wrap(495, 800)
            y -= height
            paragraph.drawOn(c, 50, y)
            y -= 10
    if y < 47:
        raise ValueError(f"Page {number} needs {47-y} more points")
    c.setStrokeColor(TEAL)
    c.line(50, 46, 545, 46)
    label(50, 27, "06    /    Theory and worked examples", 10)
    label(500, 27, f"{number}   /   {count}", 10)
    c.showPage()


if __name__ == "__main__":
    source = (HERE / "theory.md").read_text(encoding="utf-8")
    pages = source.split("\n## ")[1:]
    pdf = Canvas(str(HERE / "episode_06.pdf"), pagesize=(595, 842), invariant=1)
    pdf.setTitle("PyTorch and mini-batches | Episode 06")
    pdf.setAuthor("Building an LLM from Scratch")
    for index, page in enumerate(pages, 1):
        render(pdf, page, index, len(pages))
    pdf.save()
