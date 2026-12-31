# Episode 06 · PyTorch and mini-batches

How can three predictions update a table used by nine? Start with the [study guide](episode_06.pdf) or its [editable text](theory.md). Then work through the [executed notebook](episode_06.ipynb). The [script](lesson.py) contains the same cells and checks.

## Run

Use the whole repository for the [bundled names and license](../01_names/data/README.md). From this directory in a Python 3.12 environment run

```sh
python -m pip install -r requirements.txt
python lesson.py
```

Open the notebook in Jupyter with the same environment, or rebuild both reading copies from this directory.

```sh
python -m pip install nbformat nbclient ipykernel reportlab
python build_notebook.py
python build_pdf.py
python test_lesson.py
```

The notebook builder runs every cell in a fresh Python kernel. Edit the percent cells in lesson.py and rebuild. Each second-level heading in theory.md starts a PDF page. The tests use the lesson dependencies and nbformat.

## Check your results

All losses are mean NLL in nats per next character, including one END per name and using START only as input. The toy split is training only.

- **6a** · On anna and ava (nine targets), match all 16 NumPy gradients. At rate 0.9 the initial 1.386294 becomes 1.313649 after one full update and 0.619809 after 1,000. Try the wrong softmax axis and forgetting to clear gradients.
- **6b** · Split sorted unique names by whole spelling with Python shuffle seed 42, 80/10/10. Use 169,134 training and 21,141 validation positions. Leave test data aside. At zero weights, mean squared gradient error fell by a factor of 16.44 from batch size 16 to 256 over 128 draws each.
- **Training** · Reset the CPU generator to seed 42. After 3,000 updates of 256 draws with replacement at rate 5, training loss was 2.461887 and validation loss 2.463948. [Episode 1](../01_names/README.md) add-0.3 counts scored 2.456622 on the same validation positions. This one run does not isolate the effect of smoothing.

The recorded run used Python 3.12.14, NumPy 2.3.5 and PyTorch 2.16.0 on CPU with float64 weights. Random sequences can vary across systems and releases. See the [review record](REVIEW.md) for limitations.
