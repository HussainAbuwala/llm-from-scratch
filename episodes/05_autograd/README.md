# Episode 05 · Autograd from scratch

## 05A · Theory

[Study guide (PDF)](episode_05.pdf) · [Editable chapter](theory.md)

Follow one number through three uses. Work out why a backward pass that visits the right nodes in the wrong order can give 3 instead of 39. Then trace the same idea through a shared row of bigram scores.

## 05B · Coding

Run the [executed notebook](episode_05.ipynb) in order. Early cells rebuild the class as you learn each operation. Step 6 contains the complete class. For a single runnable version, run [lesson.py](lesson.py) from this directory using Python 3. No third-party packages are needed for the lesson.

```sh
python3 lesson.py
```

- Steps 1–4 record input objects, save local backward functions and discover the execution order.
- Steps 5–7 add exp and log, then check eight derivatives with central differences.
- Step 8 repeats [Episode 4](../04_gradients/README.md) on the nine character predictions in the training names `anna` and `ava`, including END. At rate 0.9, mean NLL falls from 1.386294 to 1.313649 after one update and 0.619809 after 1,000. These are training results only.

To rebuild the PDF, install ReportLab 4 or later and run `python3 build_pdf.py` here. Edit `theory.md` for the chapter text. Each second-level heading starts a new page.
