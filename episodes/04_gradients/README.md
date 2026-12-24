# Episode 04 · Gradients by hand

Episode 03 tried individual score changes. Here we calculate how all 16 scores affect the mean loss on the nine predictions in `anna` and `ava`, then train the model.

## 04A · Theory

[Study guide (PDF)](episode_04.pdf) · [LaTeX source and build instructions](latex/README.md)

Start with slopes and limits (pp. 3–7), follow a gradient through two parameters (pp. 8–12), then derive the bigram update (pp. 13–23). Pages 24–27 contain the practice problems and reference. Pages 28–31 compare coordinate search, cached derivatives and the simplified gradient.

Download the HTML files and open them locally to use the [offline reader](interactive/Gradients-Reader.html) for the first 27 pages, [short lesson](interactive/theory-04A.html) and [practice lab](interactive/episode-04.html).

Explore [weight changes](interactive/weight-nudge.html), [derivative direction](interactive/derivative-direction.html), [secants and tangents](interactive/secant-to-tangent.html) and [linear approximation](interactive/bowl-tangent.html).

## 04B · Coding

Open the [executed notebook](episode_04.ipynb) or run [the lesson](lesson.py) from this directory with Python 3 and NumPy.

```sh
python3 -m pip install -r requirements-coding.txt
python3 lesson.py
```

1. Reuse the Episode 03 vocabulary, encoding, softmax and loss functions.
2. Verify the chain rule against predicted probabilities minus the one-hot target.
3. Accumulate and average gradients across repeated inputs.
4. Check all 16 derivatives numerically before and after one update.
5. Train the table and compare learning rates.
6. Compare learned probabilities with the unsmoothed transition frequencies.

With a learning rate of 0.9 the mean training loss starts at 1.386294, reaches 1.313649 after one update and 0.619809 after 1,000. The optional [compact training script](train_names.py) prints intermediate matrices.
