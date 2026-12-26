# Episode 03 · From counts to weights

## Theory

Follow a character through a score lookup, softmax and negative log likelihood. Start with the [worked examples](../../EPISODE_03_THEORY.md) and [diagrams](../../canvas/episode_03_final.excalidraw). Try the [exercises](EXERCISES.md) before opening the [answers](ANSWERS.md).

Setting the END score after a to ln 2 lowers the mean training loss from 1.386294 to 1.331437. Raising it to ln 100 increases the loss to 1.806672. All three results use the same nine character predictions from anna and ava, including END, in nats per prediction.

[Optional math](OPTIONAL_MATH.md) covers one-hot encoding, matrix multiplication and target-vector cross-entropy.

## Code

Use the [setup guide](CODE_GUIDE.md) to run the [notebook](episode_03.ipynb) or [Python lesson](lesson.py). Explore the [coding exercises](CODING_EXERCISES.md) and [answers](CODING_ANSWERS.md).

Run the checks from the repository root in a virtual environment.

```sh
python3 -m pip install -r episodes/03_weights/requirements-coding.txt
python3 episodes/03_weights/verify_theory.py
python3 -m unittest discover -s episodes/03_weights -v
```

[Theory verification](../../EPISODE_03_REVIEW.md) · [Coding verification](CODING_REVIEW.md)
