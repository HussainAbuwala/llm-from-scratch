# Building an LLM From Scratch

This repository follows a language model from count tables to a small
decoder-only Transformer. Each concept is introduced with the smallest example
that can be inspected by hand, then implemented on a larger dataset.

[Series plan and learning checkpoints](SERIES_PLAN.md)

Starting with Episode 6, the [independent review workflow](REVIEW_WORKFLOW.md) covers lesson preparation and final verification before each episode commit.

## Episode 01 — The smallest language model

Episode 01 builds a character bigram model from the training names `anna` and
`ava`. It covers token boundaries, counts, normalization, generation, held-out
evaluation, negative log-likelihood, baselines, smoothing, and the limits of
one-character context.

- [Technical handout (PDF)](docs/episode-01-theory.pdf)
- [Editable presenter canvas](canvas/episode_01_presenter.excalidraw)
- [Presenter canvas, one frame per page (PDF)](docs/episode-01-canvas.pdf)
- [Presenter guide](canvas/EPISODE_01_PRESENTER_GUIDE.md)
- [YouTube upload metadata](youtube/EPISODE_01_METADATA.md)
- [Coding notebook: build a name generator](episodes/01_names/episode_01.ipynb)
- [Coding setup and verified results](episodes/01_names/README.md)
- [Short code companion guide](episodes/01_names/CODE_GUIDE.md)
- [Coding presenter walkthrough](episodes/01_names/PRESENTER_GUIDE.md)

The worked model uses rows `[START, a, n, v]` and next-token outcomes
`[a, n, v, END]`. The complete held-out path `ana` has probability `1/16`, or
`0.0625`, and average NLL `0.693147` nats per prediction.

## Episode 02 — Trigrams and the sparsity wall

Episode 02A theory materials and a separate coding companion:

- [Theory companion guide (PDF)](docs/episode-02-theory.pdf)
- [Canvas: one frame per page (PDF)](docs/episode-02-canvas.pdf)
- [YouTube release metadata](youtube/EPISODE_02A_METADATA.md)

- [Theory reference: worked arithmetic, sparsity, and practical responses](EPISODE_02_THEORY.md)
- [Theory presentation: 29 frames](canvas/episode_02_theory.html)
- [Presenter guide: narration, cues, and timing](canvas/EPISODE_02_CANVAS_GUIDE.md)
- [Editable trigram canvas](canvas/episode_02_trigrams.excalidraw)
- [Pure-Python lab and verified validation results](episodes/02_trigrams/README.md)
- [Coding notebook: trigrams and the sparsity experiment](episodes/02_trigrams/episode_02.ipynb)
- [Coding setup and learning guide](episodes/02_trigrams/CODE_GUIDE.md)
- [Coding presenter walkthrough](episodes/02_trigrams/PRESENTER_GUIDE.md)
- [Episode 02B YouTube metadata](youtube/EPISODE_02B_METADATA.md)
- [Coding-video plan](episodes/02_trigrams/CODING_VIDEO_PLAN.md)
- [Understanding checks](episodes/02_trigrams/EXERCISES.md)
- [Separate answer key](episodes/02_trigrams/ANSWERS.md)

The theory explains the mechanism with hand-counted examples, then introduces
smoothing, backoff, interpolation, and representation sharing. The separate
coding video measures the tradeoff on Episode 01's data. The executed coding notebook reports
validation selection followed by a fixed test comparison. The original study
report remains a validation-only record; Episode 02 reuses Episode 01's held-out split.

## Bridge — Counting to learning

A standalone orientation between Episode 02B and Episode 03A:

- [Recording package and learning notes](episodes/02_bridge/README.md)
- [Eleven-frame presentation](canvas/bridge_02_to_03.html)
- [Presenter script](episodes/02_bridge/PRESENTER_GUIDE.md)

Recaps the count models, acknowledges backoff/interpolation as useful ways to
reuse evidence, and explains why we next learn adjustable weights before building
shared representations. This bridge does not renumber the curriculum.

## Episode 03 — From counts to weights

Published Episode 03A follows the bridge, returning to the familiar bigram task:

- [Final edited recording canvas — 19 frames](canvas/episode_03_final.excalidraw)
- [YouTube release metadata and thumbnails](youtube/EPISODE_03A_METADATA.md)
- [Start here: theory learning and rehearsal package](episodes/03_weights/README.md)
- [Theory reference and worked arithmetic](EPISODE_03_THEORY.md)
- [20-frame offline presentation](canvas/episode_03_theory.html)
- [Editable weight-model canvas](canvas/episode_03_weights.excalidraw)
- [Presenter script and recording blocks](episodes/03_weights/PRESENTER_GUIDE.md)
- [Exercises](episodes/03_weights/EXERCISES.md) and [answer key](episodes/03_weights/ANSWERS.md)
- [Correctness and preparation review](EPISODE_03_REVIEW.md)

Characters directly select score rows; a motivated softmax turns scores into probabilities;
cross-entropy recovers the same NLL objective. Hand-set changes show an
improvement and an overshoot on `anna` / `ava`. Gradients remain Episode 04;
Episode 03B is recorded, with a NumPy coding companion and upload package.

- [03B coding notebook](episodes/03_weights/episode_03.ipynb)
- [03B setup and learning guide](episodes/03_weights/CODE_GUIDE.md)
- [03B recording walkthrough](episodes/03_weights/CODING_PRESENTER_GUIDE.md)
- [03B YouTube upload package](youtube/EPISODE_03B_METADATA.md)
- [03B verification record](episodes/03_weights/CODING_REVIEW.md)

## Episode 04 — Gradients by hand

[Theory and coding guide](episodes/04_gradients/README.md) · [Study PDF](episodes/04_gradients/episode_04.pdf) · [NumPy notebook](episodes/04_gradients/episode_04.ipynb)

## Episode 05 — Autograd from scratch

Build a scalar reverse-mode engine in pure Python. Check its gradients numerically and repeat Episode 04’s training run using a single `loss.backward()` per update.

[Theory and coding guide](episodes/05_autograd/README.md) · [Study PDF](episodes/05_autograd/episode_05.pdf) · [Executed notebook](episodes/05_autograd/episode_05.ipynb) · [Python lesson](episodes/05_autograd/lesson.py)

## Repository map

- `docs/` — audience handouts and reproducible PDF sources
- `canvas/` — Excalidraw files, generators, and presenter notes
- `youtube/` — titles, descriptions, chapters, and thumbnail assets
- `EPISODE_01_THEORY.md` — detailed development reference

See [RESEARCH_STANDARD.md](RESEARCH_STANDARD.md) for the evidence and citation
policy used throughout the series.
