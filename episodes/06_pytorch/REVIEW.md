# Episode 6 · PyTorch and mini-batches

## Pre-learning

2026-12-27 · Draft 1 covers checkpoints 6a and 6b, the teaching outline, hand example and reference.py. Antigravity listed gemini-4-neon-high. The first plan-mode request returned no review because shell access was denied. Retried with the same materials inline and no tools.

### Local checks

Codex Python 3.12.14 with NumPy 2.3.5 and temporary venv PyTorch 2.16.0, CPU float64. The system python3 launcher failed. PyTorch aborted inside the sandbox. The approved run outside it succeeded.

- Ran Episode 5 lesson.py and confirmed 0.61980871 after 1,000 steps. Independently calculated all gradients and the first update with Node.
- From this directory ran `OMP_NUM_THREADS=1 /private/tmp/lesson6-env-D1ujfmVo/bin/python reference.py`. On anna and ava, nine training character predictions including END, START input only, mean NLL in nats per prediction fell from 1.386294 to 1.313649 at rate 0.9. All 16 gradients matched NumPy. Repeating backward on a fresh graph without clearing doubled the gradient.
- Bundled sorted unique names, Python shuffle seed 42, 80/10/10, same boundary and scoring rules. At zero weights, 128 independent draws per size from 169,134 training positions with replacement. For batch sizes 16 and 256 the norms of mean gradient errors were 0.01969 and 0.00532. RMS individual errors were 0.24550 and 0.06054. Larger batches reduce expected variance, without guarantees for any single draw.
- After 3,000 updates of size 256 at rate 5, validation mean NLL was 2.464516 versus 2.456622 for add-0.3 counts on 21,141 validation targets. One run, no test scoring.

### Teaching sequence

Recall Episode 5's shared scalar paths. Ask for the shape of selected scores for a → n and a → v before expanding to nine positions. Distinguish input IDs from target IDs. Normalize across outcomes and average over positions. At zero, W[a,n] receives (0.25 − 1 + 3 × 0.25)/9. Ask why a zero gradient can occur for a frequently used row. Predict the effect of skipping gradient clearing. Then predict how batch size affects noise at fixed weights and explain why uniform name sampling followed by a uniform position favors positions in short names. Keep bigrams until the learner can explain what information that one input row loses.

### Independent review and decisions

Completed via Antigravity with `--model gemini-4-neon-high --effort high --mode plan`. Gemini independently derived the gradients, loss update and variance scaling for 6a and 6b. It recommended revision before teaching. No critical findings. Gemini did not execute code, see the dataset or inspect external sources. Codex revised the draft and repeated the local command successfully with the same results.

| Severity | Location and finding | Evidence | Codex decision and reason | Correction and retest |
|---|---|---|---|---|
| Major | 6a autograd mechanics | Fresh losses accumulate into grad | Accepted. Explain tracking, clearing, copy, double precision and untracked updates. No assumption that float32 always fails. | Annotated steps, double-gradient check passed |
| Major | 6a loss shortcut | A wrong axis changes normalization | Accepted. Show log softmax then target lookup and mean before using cross entropy. | Equality passed before and after update |
| Major | 6b noise measures | Sum entry variances then take square root | Accepted. Distinguish error of mean from RMS per batch | Labeled outputs, observed ratio 4.05 vs predicted 4 |
| Major | encode offsets | a is row 1 and column 0 | Accepted. Trace separate alphabets before indexing | Two-position check passed |
| Major | 6b sampling and diagnostics | Name-first probabilities 1/10 and 1/8 differ from 1/9 | Accepted. Rate 5 is an exploratory choice for a larger table, checked for progress only | Bias check passed, full training mean NLL 3.295837 to 2.462983 |
| Minor | NumPy and counts | Initial gradient uses uniform probabilities. Log counts normalize via softmax | Accepted. Annotated both. General nonzero NumPy comparison deferred to pre-commit | Initial parity and count baseline reproduced |
| Minor | Path and edge cases | Relative path depended on working directory | Accepted. Resolve from file. Scope limited to bundled nonempty lowercase names | Rerun passed |
| Minor | Provenance | Full theory guide pending | Deferred to pre-commit. Verify sources and label software choices and simplifications | Pending |

Source leads for the guide include PyTorch documentation for cross_entropy, Tensor.backward and no_grad, and Goodfellow et al., Deep Learning §8.1.3. The pre-commit review remains pending.

### During teaching · MSE experiment for pre-commit review

Switched the reference experiment from Frobenius distances to squared error averaged over 729 entries at the learner's request. Repeated the local run above. For 128 draws per size, MSE of the mean gradient was 5.32024e-7 (16) and 3.87948e-8 (256). Mean individual MSE was 8.26722e-5 and 5.02831e-6 respectively, ratio 16.44 versus 16 expected from inverse batch-size scaling. Zero weights verified before training. One seed supports the prediction but cannot prove unbiasedness. Training results unchanged. Include the revised experiment in the pre-commit review.

## Pre-commit

2026-12-30 · Gemini Neon (High), Antigravity `--model gemini-4-neon-high --effort high --mode plan`. The model was listed by agy models. One fresh pre-commit session reviewed candidate A for 6a and 6b with the common and pre-commit briefs. Recommendation was approve after minor fixes. No critical or major findings. Codex owns the corrections and retests below.

Gemini received the standards, editable guide, PDF text, executed notebook, lesson with exercises and answers, builders, tests, requirements, episode README and clean-run output. It checked the chain rule, all 16 initial entries, first update, three-position example, variance, quadratic losses and MSE ratio by hand. It compared supplied outputs without executing code, browsing, inspecting the PDF visually or accessing any names, earlier verdicts or chat logs.

| Severity | Location and finding | Evidence | Codex decision and reason | Correction and retest |
|---|---|---|---|---|
| Minor | Guide sources pointed to PyTorch 2.12 | Runtime 2.16.0 | Accepted for version alignment | Checked 2.16 autograd, cross-entropy and log-softmax pages and updated the PDF links |
| Minor | Stable softmax hid overflow | Raw exp of 1000 and 1001 overflows float64 | Accepted to show the failure directly | Added inf and NaN checks and the equal-loss trap at zero logits |
| Minor | Motivation for changing the rate | Row gradients scale with input frequency and prediction error | Accepted as a reason for a trial only | Explained unequal row shares on pages 4 and 11 and in the notebook. No universal rule or tuning claim |
| Minor | Provenance labels and checks | Probability theory, toy quadratic and training choices have different scope | Accepted for clarity | Added page 1 scope and verification note. Theoretical references are on page 12 |

### Local checks and limitations

- Clean candidate from a temporary Git index based on 2558ff4 with only the episode and navigation changes, exported by git checkout-index. macOS arm64, Python 3.12.14, NumPy 2.3.5, PyTorch 2.16.0 CPU float64, ReportLab 4.4.9, nbformat 5.11.1, nbclient 0.11.0 and ipykernel 7.4.0. From the episode directory run `python lesson.py`, `python build_notebook.py`, `python build_pdf.py` and `python test_lesson.py -v`. The final lesson.py supersedes the pre-learning draft reference.py.
- The guide assumes the Episode 4 chain rule and Episode 5 shared graph. Added explanations for paired indexing, broadcasting and population variance. With-replacement draws are a project choice. No inference about all optimizers or neural networks follows from one quadratic. Histories an and en share a final row, motivating Episode 7.
- Toy train only, nine character predictions including END. Verified all gradients by NumPy at zero and after one update. Mean NLL 1.386294 to 1.313649 to 0.619809 after 0, 1 and 1,000 full updates. Three-position batches at rates 0.9, 0.1 and linear decay ended at 0.678577, 0.653966 and 0.626437. The quadratic check near w=0.5 also gave 1.60 and 0.248625 by averaging the two outcomes directly.
- Bundled names checksum matched Episode 1 provenance. Same seed-42 whole-name split, START only as input, END once per name. The 128-batch MSE comparison reproduced 16.44. For training, a new seed-42 generator isolates training from the noise experiment. The earlier draft shared a generator and scored 2.464516. This explains the two runs. With a fresh generator the full train and validation results are 2.461887 and 2.463948 nats per prediction on 169,134 and 21,141 positions. A separate Python Counter calculation confirmed add-0.3 validation 2.456622 and eight positions with unseen pairs. No test scoring.
- One seed and fixed budgets. No runtime speedup or general convergence claim. The 2.16 documentation and Deep Learning chapters 3 and 8 were checked locally. Gemini reviewed candidate A only. Codex added the unseen-transition count to illustrate smoothing and checked the final revision independently.
- Final retest after corrections passed all three tests. Fresh execution of the 33-cell notebook matched script stdout, both notebook and PDF rebuilds matched byte for byte, and all 12 PDF pages were rendered and visually inspected. Local Jupyter reported an unencrypted kernel transport warning. No remote kernel was used.
