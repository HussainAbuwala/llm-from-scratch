# Episode 03A · Preparation review

Prepared September 28, 2026. Scope: theory learning and rehearsal materials.

## Prepared

- [Theory reference](EPISODE_03_THEORY.md), with prerequisites, established
  concepts, project choices, limitations, authoritative sources and worked math.
- [Twelve understanding checks](episodes/03_weights/EXERCISES.md), a challenge,
  and a [separate answer key](episodes/03_weights/ANSWERS.md).
- [NumPy verifier](episodes/03_weights/verify_theory.py) and ten concept tests.

## Correctness decisions

1. Input rows `[START,a,n,v]` differ from output columns `[a,n,v,END]`.
   The current character selects a row by lookup; the actual target selects
   the probability scored by NLL. One-hot notation is optional reference material.
2. The toy corpus contributes 9 targets, including two END targets. Aggregate
   NLL weights predictions equally, not names equally.
3. Chosen weights and count-derived weights are explicitly labeled. There is
   no claim that an optimizer produced them or that this is a new benchmark.
4. The helpful change yields full training NLL **1.331437** from **1.386294**.
   The overshoot yields **1.806672**, despite its low individual END loss.
5. Softmax normalizes each output row. It does not sample a token. A common
   score shift preserves probabilities; scaling generally changes them.
6. Maximum subtraction handles ordinary exponential overflow; log-softmax
   avoids taking the logarithm of an underflowed probability. Mathematical
   positivity is distinguished from floating-point behavior.
7. Log pseudo-counts reproduce positive add-k probabilities. Finite logits
   cannot exactly reproduce the zeros of an unsmoothed count row.
8. The unrestricted bigram rows remain independent. Longer context and richer
   learned sharing are not benefits established by this lesson. Gradients
   remain Episode 04; embeddings and the MLP remain Episode 07.

## Verification

- Ten concept tests passed using the existing Python 3.14.2 / NumPy 2.5.3
  environment. They check boundaries, counts, one-hot selection, per-row
  softmax, shift/scale behavior, stable loss under underflow, target selection,
  helpful and harmful changes, prediction weighting, add-k equivalence, the
  held-out ana path, and independence across input rows.

Reproduce the mathematical checks:

```bash
.venv/bin/python -m unittest discover -s episodes/03_weights -p 'test_*.py' -v
.venv/bin/python episodes/03_weights/verify_theory.py
```

Sources were checked against the author-published *Dive into Deep Learning*
softmax-regression chapter, Stanford CS231n notes, and official NumPy matmul
documentation. Links and concept attribution are in the theory reference.
