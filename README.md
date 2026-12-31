# Building an LLM from scratch

Build a small decoder-only Transformer on a laptop, starting with a model that counts adjacent characters. Each episode works through a small example by hand, implements it and checks the result.

[Series plan and learning checkpoints](SERIES_PLAN.md)

## Study guides and code

| Episode | Theory | Code |
|---|---|---|
| 01 · The smallest language model | [Notes](EPISODE_01_THEORY.md) · [PDF](docs/episode-01-theory.pdf) | [Notebook](episodes/01_names/episode_01.ipynb) · [Setup and results](episodes/01_names/README.md) |
| 02 · Trigrams and the sparsity wall | [Notes](EPISODE_02_THEORY.md) · [PDF](docs/episode-02-theory.pdf) | [Notebook](episodes/02_trigrams/episode_02.ipynb) · [Experiments](episodes/02_trigrams/README.md) |
| Bridge · Counting to learning | [Why learn weights?](episodes/02_bridge/THEORY.md) | — |
| 03 · From counts to weights | [Notes](EPISODE_03_THEORY.md) · [Optional math](episodes/03_weights/OPTIONAL_MATH.md) | [Notebook](episodes/03_weights/episode_03.ipynb) · [NumPy checks](episodes/03_weights/README.md) |
| 04 · Gradients by hand | [PDF](episodes/04_gradients/episode_04.pdf) | [Notebook](episodes/04_gradients/episode_04.ipynb) · [Training guide](episodes/04_gradients/README.md) |
| 05 · Autograd from scratch | [Notes](episodes/05_autograd/theory.md) · [PDF](episodes/05_autograd/episode_05.pdf) | [Notebook](episodes/05_autograd/episode_05.ipynb) · [Python lesson](episodes/05_autograd/lesson.py) · [Checks](episodes/05_autograd/README.md) |
| 06 · PyTorch and mini-batches | [Notes](episodes/06_pytorch/theory.md) · [PDF](episodes/06_pytorch/episode_06.pdf) | [Notebook](episodes/06_pytorch/episode_06.ipynb) · [Python lesson](episodes/06_pytorch/lesson.py) · [Checks](episodes/06_pytorch/README.md) |

Clone or download the whole repository so the notebooks can find the [names dataset and license](episodes/01_names/data/README.md) and local helpers. Follow the setup instructions for each episode and run the cells in order.

## Theory diagrams

- Episode 01 · [PDF](docs/episode-01-canvas.pdf) · [Editable diagrams](canvas/episode_01_presenter.excalidraw)
- Episode 02 · [PDF](docs/episode-02-canvas.pdf) · [Editable diagrams](canvas/episode_02_trigrams.excalidraw)
- [Counting to learning](canvas/bridge_02_to_03.excalidraw) · [Episode 03](canvas/episode_03_final.excalidraw)

See [PDF build instructions](docs/README.md), the [research standard](RESEARCH_STANDARD.md) and the [independent review workflow](REVIEW_WORKFLOW.md) starting with Episode 6.
