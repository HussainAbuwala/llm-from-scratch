"""Build an executed notebook directly from the lesson's percent cells."""
from pathlib import Path
import re
import nbformat as nb
from nbclient import NotebookClient

here = Path(__file__).resolve().parent
source = (here / "lesson.py").read_text()
book = nb.v4.new_notebook()
book.metadata.kernelspec = dict(name="python3", language="python", display_name="Python 3")
for i, block in enumerate(re.split(r"^# %%", source, flags=re.M)[1:]):
    tag, content = block.split("\n", 1)
    if tag.strip() == "[markdown]":
        text = "\n".join(line[2:] for line in content.splitlines())
        cell = nb.v4.new_markdown_cell(text.strip())
    else:
        cell = nb.v4.new_code_cell(content.strip())
    cell.id = f"episode06-{i:02d}"
    book.cells.append(cell)
NotebookClient(book, timeout=120, record_timing=False, coalesce_streams=True, kernel_name="python3").execute(cwd=str(here))
nb.validate(book)
nb.write(book, here / "episode_06.ipynb")
