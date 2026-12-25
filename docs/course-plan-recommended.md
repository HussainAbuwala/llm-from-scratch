# Building an LLM from scratch after Episode 4

**Keep all 14 episodes in order.** Leave Episodes 1–4 intact. The 27 checkpoints below divide Episodes 5–14 into manageable steps toward a laptop-trained decoder-only Transformer.

**For each checkpoint**, expose a limitation, work through the mathematics it requires and run one revealing test. Change one thing at a time where possible. Share notebooks across checkpoints and keep videos optional.

## Episode 5. Automate the calculus

**5a. Why do gradients add, and why does order matter?** Set a = 2, b = 3, c = a × b and y = c² + c. Trace the two uses of c in the square and the direct addition. Together they give dy/dc = 6 + 6 + 1 = 13 and dy/da = 39. If only the direct contribution reaches a, the result is 3. Accumulate all contributions before propagating through c once.

**5b. Build scalar autograd.** Implement a Value object with addition, multiplication, exp and log. Traverse the graph in reverse topological order. For four zero logits and target n in [a, n, v, END], compute log(sum(exp(scores))) minus the target score. Verify [0.25, −0.75, 0.25, 0.25] against Episode 4 and finite differences. Stop at scalars.

## Episode 6. Change the tool, then scale the data

**6a. PyTorch parity.** Use the nine predictions from anna and ava. Predict the shapes of the selected score rows, normalize across outcomes and average over targets. Clear gradients between steps. Match all 16 NumPy gradients and the first loss update from 1.386294 to 1.313649 at a learning rate of 0.9.

**6b. All names.** Keep the bigram architecture and scale to 169,134 training targets. Sample prediction positions uniformly. At fixed weights compare a full gradient with the average of several mini-batch gradients. Study sampling noise by changing batch size. The smoothed count model is a reference. A learned unsmoothed model need not match its validation loss exactly.

## Episode 7. From features to shared representations

**7a. One score.** Hand-pick character features such as “is a vowel”. Multiply each feature by its weight and sum. Change one weight and observe how all characters with that feature are affected. That shared effect motivates the dot product.

**7b. Many scores.** Stack weight vectors into columns. Check XW + b against a loop, then derive one weight gradient by summing contributions across two examples. Verify the matrix result XᵀG against PyTorch, where G is the gradient of loss with respect to scores. Defer general Jacobian theory.

---

## Episode 7 continued. Does sharing help?

**7c. Learn the features.** Replace hand-picked features with a trainable embedding table. Concatenate vectors for several positions. Show that an update to the vector for “a” affects both “an” and “av”, while their full inputs remain different.

**7d. Learn interactions.** Collapse two affine layers into one. Show why one line cannot separate the four XOR points. Introduce a nonlinear activation, work out its derivative and fit the four cases before returning to names.

**7e. Test the MLP.** Train a three-character and a five-character multilayer perceptron using the same split, vocabulary, START padding and scored END targets as Episode 2. Report mean negative log likelihood in nats per prediction across several seeds. Use the full validation set and break it down by context frequency in training.

### The first experiment worth publishing

The [Episode 2 count baseline](https://github.com/HussainAbuwala/llm-from-scratch/tree/main/episodes/02_trigrams) uses add-0.1 smoothing at both lengths. These figures were recalculated from the bundled names, using 21,141 validation predictions. Rare means fewer than ten training occurrences, including zero.

- **Three characters.** Overall loss 2.1269. Rare-context loss 2.4203 across 1,495 predictions, including 176 with unseen contexts.
- **Five characters.** Overall loss 2.3864. Rare-context loss 2.5607 across 8,439 predictions, including 2,746 with unseen contexts.

Compare each MLP with counts at the same length. Then ask whether the five-character MLP beats the strongest count baseline overall. Report unseen, seen 1–9 times and seen at least 10 times separately. The rare subsets differ across lengths. A win over the five-character table alone does not establish a win over the best count model.

## Episode 8. Diagnose training before changing it

**8a. Find the failure.** Fit one tiny batch. If that succeeds, sweep learning rates and compare training and validation curves. Distinguish poor optimization from overfitting before changing the model.

**8b. Starting weights.** Plot activation and gradient scales across layers. For uncorrelated terms, variances add. Use that fact to predict how increasing the input width changes a sum’s scale. Test the prediction by varying initialization. Reuse this reasoning in attention.

**8c. Better updates.** Demonstrate oscillation before momentum and uneven gradient scales before Adam. If weight growth or a validation gap warrants it, compare Adam with decoupled weight decay in AdamW. Give each optimizer a comparable learning-rate search and compute budget. Keep a change only if the evidence supports it.

---

## Episode 9. What changes when the clue moves?

**9a. Test fixed slots.** A concatenated MLP has separate input weights for each offset. It can learn the same rule at several offsets, but the architecture does not tie those weights together. Shuffle records [(A, 7), (B, 3), (C, 9)] and query (B, ?). Each record is one vector. Test a full-window MLP on new pairings and positions. Keep its accuracy as the baseline.

## Episode 10. Build attention one decision at a time

**10a. Predict all prefixes together.** Feed [START, a, n] with targets [a, n, END]. The second input already reveals the first target. Show why unrestricted mixing leaks answers. Trace batch, time and vocabulary axes from inputs (B, T) to logits (B, T, V). Multiply queries shaped (B, T, d) by transposed keys shaped (B, d, T) to get (B, T, T).

**10b. Look back safely.** Turn [2, 4, 9] into prefix means [2, 3, 5] using lower-triangular weights. Change the final input and verify earlier outputs stay fixed. Apply that test to every later decoder.

**10c. Choose what to read.** Uniform averaging ignores the query. Use hand-set matching scores and softmax to retrieve a value from Episode 9. The query specifies what to find, the key identifies a record and the value supplies its answer.

**10d. Learn one head.** Replace hand-set projections with shared query, key and value matrices. Under independent, zero-mean, unit-variance components, a width-d dot product has variance d. Compare softmax concentration with and without division by √d.

**10e. Represent order.** At the final question mark, one token-only attention layer sees the same collection in “A B ?” and “B A ?”. Ask for the first symbol. Test before and after adding position embeddings. Causality limits access. Positions identify order.

## Episode 11. Build and test a Transformer block

**11a. Multiple heads.** Compare one head of width 64 with four of width 16. Trace splitting, concatenation and projection. Check whether distinct attention patterns help at fixed total width.

**11b. Process each result.** Reuse the MLP at each position to transform the features that attention mixed. Verify that the same weights apply at every position.

**11c. Residual paths.** Stack layers and compare gradient norms with and without x + sublayer(x). Trace the direct derivative through the addition.

**11d. Layer normalization.** Normalize across features within each token. Inspect the mean, variance and effect of the numerical stabilizer before learned scale and bias. Compare one and two positioned blocks on separate tokens “A 7 B 3 C 9 B”. Measure whether depth helps bind neighboring tokens. Neither outcome is required.

---

## Episode 12. Build GPT on familiar data

**12a. Assemble the decoder on names.** Keep the character vocabulary and data split. Shift the targets, right-pad variable-length batches and ignore padded targets in the loss. Count END once per name. Sum valid losses and divide by the number of valid targets. The validation count must still be 21,141. Compare padded batches with scoring one name at a time.

Run the leakage test and overfit one batch. Compare counts, MLP and GPT on validation loss. Record context lengths, parameter counts and training budgets. Any model can win.

**Name generator milestone.** Draw 100 unfiltered samples per model under the same sampling rules. Shuffle them and rate plausibility without seeing the model labels. Report the fractions that are distinct and absent from training, plus unfinished samples. Save the best generator with random and prefix-based generation, such as completing “hus”.

**Optional architecture comparison.** Hide a middle token and allow attention on both sides to illustrate an encoder. Sketch how a decoder reads a separate encoder’s outputs. Only the decoder needs a full build.

## Episode 13. Change the corpus, then the tokenizer

**13a. Establish a text baseline.** Choose licensed running text and split by document before fitting anything. Keep character tokenization while adapting the loader to contiguous blocks. Record which targets each block scores so validation neither skips nor double-counts positions. Establish a fresh baseline on the new corpus.

**13b. Test byte pair encoding.** A simple attention head forms T × T scores. Shorter sequences reduce that cost, while a larger vocabulary expands the output layer. Merge one frequent byte pair by hand, train the tokenizer on training text only and test UTF-8 round trips. Retrain and compare on identical held-out bytes with consistent boundary rules.

Report bits per byte as total negative log likelihood in nats divided by ln 2 and then by the source byte count. Record the compute budget and effective context in bytes. Raw loss per token is not comparable when token boundaries change.

## Episode 14. Train, resume and generate

**14a. Run within a laptop budget.** Measure memory, throughput and validation loss on a short trial. Save model, optimizer, any scheduler, random state and data position. Under deterministic settings compare the next update after resuming with an uninterrupted run.

**14b. Separate sampling from evaluation.** Freeze model choices before final testing. Hold prompts and weights fixed while comparing greedy decoding, temperature, top-k and top-p. Explain why samples can change while the original model’s test loss stays fixed.

**Done.** Ship a checkpoint with its tokenizer, a reproducible generation command, the held-out score with its denominator and one explained failure. End the course here.
