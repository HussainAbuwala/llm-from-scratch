"""Run from a fresh interpreter and compare the checked-in notebook with the lesson."""
import contextlib
import io
from pathlib import Path
import runpy
import unittest

import nbformat
import torch

HERE = Path(__file__).resolve().parent


class Episode06(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            cls.data = runpy.run_path(str(HERE / "lesson.py"))

    def test_encoding_and_reference(self):
        d = self.data
        x, y = d["encode"](["anna", "ava"])
        self.assertEqual(x.tolist(), [0, 1, 14, 14, 1, 0, 1, 22, 1])
        self.assertEqual(y.tolist(), [0, 13, 13, 0, 26, 0, 21, 0, 26])
        counts = d["counts"]
        expected = (counts.sum(1, keepdim=True) / 27 - counts) / len(d["yt"])
        torch.testing.assert_close(d["full"], expected, atol=1e-12, rtol=0)

    def test_sampling_and_loss(self):
        d = self.data
        self.assertTrue(12 < d["errors"][0] / d["errors"][1] < 20)
        self.assertLess(d["val_loss"], 2.5)
        self.assertAlmostEqual(d["baseline"], 2.456622, places=6)
        # Cross-check the mean by weighting transitions with validation counts.
        freq = torch.bincount(d["xv"] * 27 + d["yv"], minlength=729).reshape(27, 27)
        loss = -(freq * d["W"].detach().log_softmax(1)).sum() / freq.sum()
        self.assertAlmostEqual(loss.item(), d["val_loss"], places=12)

    def test_notebook(self):
        book = nbformat.read(HERE / "episode_06.ipynb", as_version=4)
        nbformat.validate(book)
        cells = [c for c in book.cells if c.cell_type == "code"]
        blocks = (HERE / "lesson.py").read_text().split("# %%")[1:]
        self.assertEqual([c.source for c in cells],
                         [b.strip() for b in blocks if not b.startswith(" [markdown]")])
        self.assertEqual([c.execution_count for c in cells], list(range(1, len(cells) + 1)))
        self.assertFalse(any(o.output_type == "error" for c in cells for o in c.outputs))


if __name__ == "__main__":
    unittest.main()
