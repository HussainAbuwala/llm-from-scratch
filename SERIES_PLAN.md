# Building an LLM from scratch

This is the **single source of truth** for the 14 episodes, their scope and learning checkpoints.
Episodes 1–5 are complete. Continue with [Episode 6](#episode-6-pytorch-and-mini-batches).
The 25 checkpoints in Episodes 6–14 are places to pause within lessons. Several can share a notebook.

## Goal and scope

Build a small decoder-only Transformer from scratch, train it on a laptop and generate text.
First compare the models on names and save a working name generator in Episode 12.
Then move to longer text. Instruction tuning, preference training, compression and production serving
are outside this series.

## How to work through an episode

1. Show the limitation of the current approach. Predict what will happen before running the experiment.
2. Introduce each mathematical idea when the example needs it. Work through the smallest useful case by hand.
3. Implement it, check the result and investigate one plausible failure. Change one thing at a time where practical.
4. Record the result and why it matters. A runnable example, a correctness check and a short note complete a checkpoint.

Videos and presenter canvases are optional. When recording, reuse the character cards, count tables,
probability bars and surprise chart. Match the hand calculation to the code output.
For publication, follow the [research standard](RESEARCH_STANDARD.md) and verify the code and tests
from a clean checkout.

Use mean negative log likelihood (NLL) throughout. Report the dataset, split, tokenizer, boundaries
and denominator with each loss. Compare nats per prediction only under matching conventions.
Use bits per byte across tokenizers on the same text. Make decisions on validation data before final testing.

## Completed episodes

### Episode 1. The smallest language model

Use [pure Python](episodes/01_names/README.md) to count adjacent letters, turn counts into probabilities
and sample names. Introduce boundaries, logarithms, held-out loss, baselines and add-k smoothing.

### Episode 2. Trigrams & the sparsity wall

[Lengthen the context](episodes/02_trigrams/README.md) and measure how quickly the number of possible
contexts grows. More history eventually hurts this smoothed count model on validation data.
The [counting-to-learning bridge](episodes/02_bridge/README.md) explains why we try adjustable weights.
Backoff and interpolation remain alternatives outside this comparison.

### Episode 3. From counts to weights

[Use NumPy](episodes/03_weights/README.md) to select a row of scores, turn it into probabilities with
softmax and score the actual next letter. Hand changes can improve the loss or overshoot.
Keep one-hot input notation optional until matrix multiplication has a practical use.

### Episode 4. Gradients by hand

[Use the chain rule](episodes/04_gradients/README.md) to differentiate the mean loss on nine predictions
from `anna` and `ava`. Accumulate repeated inputs, verify all 16 derivatives numerically and train the table.
How can we automate that calculation when the model changes?

### Episode 5. Autograd from scratch

[Build a pure Python engine](episodes/05_autograd/README.md) and reproduce Episode 4’s training results on all nine predictions.

**5a. Why do gradients add, and why does order matter?** Set a = 2, b = 3, c = a × b and y = c² + c. Trace the two uses of c in the square and the direct addition. Together they give dy/dc = 6 + 6 + 1 = 13 and dy/da = 39. If only the direct contribution reaches a, the result is 3. Accumulate all contributions before propagating through c once.

**5b. Build scalar autograd.** In pure Python, implement a `Value` object with addition, multiplication, exp and log. Traverse the graph in reverse topological order. For four zero logits and target n in [a, n, v, END], compute log(sum(exp(scores))) minus the target score. Verify [0.25, −0.75, 0.25, 0.25] against Episode 4 and finite differences. Stop at scalars.

## Learning and training

### Episode 6. PyTorch and mini-batches

**6a. PyTorch parity.** Switch to PyTorch for Episodes 6–14. Use `.backward()` on the nine predictions from anna and ava. Predict the shapes of the selected score rows, normalize across outcomes and average over targets. Clear gradients between steps. Match all 16 NumPy gradients and the first loss update from 1.386294 to 1.313649 at a learning rate of 0.9.

**6b. All names.** Keep the bigram architecture and scale to 169,134 training targets. Sample prediction positions uniformly. At fixed weights compare a full gradient with the average of several mini-batch gradients. Study sampling noise by changing batch size. The smoothed count model is a reference. A learned unsmoothed model need not match its validation loss exactly.

### Episode 7. Embeddings and the MLP

**7a. One score.** Hand-pick character features such as “is a vowel”. Multiply each feature by its weight and sum. Change one weight and observe how all characters with that feature are affected. That shared effect motivates the dot product.

**7b. Many scores.** Stack weight vectors into columns. Check XW + b against a loop, then derive one weight gradient by summing contributions across two examples. Verify the matrix result XᵀG against PyTorch, where G is the gradient of loss with respect to scores. Defer general Jacobian theory.

**7c. Learn the features.** Replace hand-picked features with a trainable embedding table. Concatenate vectors for several positions. Show that an update to the vector for “a” affects both “an” and “av”, while their full inputs remain different.

**7d. Learn interactions.** Collapse two affine layers into one. Show why one line cannot separate the four XOR points. Introduce a nonlinear activation, work out its derivative and fit the four cases before returning to names.

**7e. Test the MLP.** Train a three-character and a five-character multilayer perceptron using the same split, vocabulary, START padding and scored END targets as Episode 2. Report mean negative log likelihood in nats per prediction across several seeds. Use the full validation set and break it down by context frequency in training.

#### Does sharing help on rare contexts?

The [Episode 2 count baseline](episodes/02_trigrams/README.md) uses add-0.1 smoothing at both lengths. These figures were recalculated from the bundled names, using 21,141 validation predictions. Rare means fewer than ten training occurrences, including zero.

- **Three characters.** Overall loss 2.1269. Rare-context loss 2.4203 across 1,495 predictions, including 176 with unseen contexts.
- **Five characters.** Overall loss 2.3864. Rare-context loss 2.5607 across 8,439 predictions, including 2,746 with unseen contexts.

Compare each MLP with counts at the same length. Then ask whether the five-character MLP beats the strongest count baseline overall. Report unseen, seen 1–9 times and seen at least 10 times separately. The rare subsets differ across lengths. A win over the five-character table alone does not establish a win over the best count model.

### Episode 8. Diagnosing training

**8a. Find the failure.** Fit one tiny batch. If that succeeds, sweep learning rates and compare training and validation curves. Distinguish poor optimization from overfitting before changing the model.

**8b. Starting weights.** Plot activation and gradient scales across layers. For uncorrelated terms, variances add. Use that fact to predict how increasing the input width changes a sum’s scale. Test the prediction by varying initialization. Reuse this reasoning in attention.

**8c. Better updates.** Demonstrate oscillation before momentum and uneven gradient scales before Adam. If weight growth or a validation gap warrants it, compare Adam with decoupled weight decay in AdamW. Give each optimizer a comparable learning-rate search and compute budget. Keep a change only if the evidence supports it.

## Attention and the Transformer

### Episode 9. When the clue moves

**9a. Test fixed slots.** A concatenated MLP has separate input weights for each offset. It can learn the same rule at several offsets, but the architecture does not tie those weights together. Shuffle records [(A, 7), (B, 3), (C, 9)] and ask for the number paired with B. Each record is one vector. Test a full-window MLP on new pairings and positions. Save the data split and the MLP’s accuracy overall and by position of the matching record for 10d.

### Episode 10. Self-attention from scratch

**10a. Predict all prefixes together.** Feed [START, a, n] with targets [a, n, END]. The second input already reveals the first target. Show why unrestricted mixing leaks answers. Trace the shapes from input IDs (B, T) to scores (B, T, V). Each of B sequences makes a prediction at each of T positions over V possible outcomes.

**10b. Look back safely.** Turn [2, 4, 9] into prefix means [2, 3, 5]. Draw a table with one row per prediction position and one column per input position. Give equal weight to the current and earlier inputs and zero weight to future inputs. This causal mask leaves a lower-triangular pattern. Stack one table per sequence to get (B, T, T). Change the final input and verify earlier outputs stay fixed. Apply that test to every later decoder.

**10c. Choose what to read.** Uniform averaging ignores the query. Use hand-set matching scores and softmax to retrieve a value from Episode 9. The query specifies what to find, the key identifies a record and the value supplies its answer.

**10d. Learn one head.** Learn shared projections for queries, keys and values. To fill the table from 10b with match scores, multiply queries shaped (B, T, d) by transposed keys shaped (B, d, T). The result has shape (B, T, T), with one dot product per pair of positions. Here d is the number of features in each query and key. Under independent, zero-mean, unit-variance components, each dot product has variance d. Compare softmax concentration with and without division by √d.

**Did attention help when the clue moved?** Train the head on the same paired records as the MLP in 9a. Evaluate both on the same held-out examples. Compare retrieval accuracy overall and by position of the matching record. Show where either model still makes mistakes.

**10e. Represent order.** At the final question mark, one token-only attention layer sees the same collection in “A B ?” and “B A ?”. Ask for the first symbol. Test before and after adding position embeddings. Causality limits access. Positions identify order.

### Episode 11. The Transformer block

**11a. Multiple heads.** Compare one head of width 64 with four of width 16. Trace splitting, concatenation and projection. Check whether distinct attention patterns help at fixed total width.

**11b. Process each result.** Reuse the MLP at each position to transform the features that attention mixed. Verify that the same weights apply at every position.

**11c. Residual paths.** Stack layers and compare gradient norms with and without x + sublayer(x). Trace the direct derivative through the addition.

**11d. Layer normalization.** Normalize across features within each token. Inspect the mean, variance and effect of the numerical stabilizer before learned scale and bias. Compare one and two positioned blocks on separate tokens “A 7 B 3 C 9 B”. Measure whether depth helps bind neighboring tokens. Neither outcome is required.

### Episode 12. GPT on names

**12a. Assemble the decoder on names.** Keep the character vocabulary and data split. Shift the targets, right-pad variable-length batches and ignore padded targets in the loss. Count END once per name. Sum valid losses and divide by the number of valid targets. The validation count must still be 21,141. Compare padded batches with scoring one name at a time.

Run the leakage test and overfit one batch. Compare counts, MLP and GPT on validation loss. Record context lengths, parameter counts and training budgets. Any model can win.

**Name generator milestone.** Draw 100 unfiltered samples per model under the same sampling rules. Shuffle them and rate plausibility without seeing the model labels. Report the fractions that are distinct and absent from training, plus unfinished samples. Save the best generator with random and prefix-based generation, such as completing “hus”.

**Optional architecture comparison.** Hide a middle token and allow attention on both sides to illustrate an encoder. Sketch how a decoder reads a separate encoder’s outputs. Only the decoder needs a full build.

## Text and generation

### Episode 13. From characters to BPE

**13a. Establish a text baseline.** Choose licensed running text and split by document before fitting anything. Keep character tokenization while adapting the loader to contiguous blocks. Record which targets each block scores so validation neither skips nor double-counts positions. Establish a fresh baseline on the new corpus.

**13b. Test byte pair encoding.** A simple attention head forms T × T scores. Shorter sequences reduce that cost, while a larger vocabulary expands the output layer. Merge one frequent byte pair by hand, train the tokenizer on training text only and test UTF-8 round trips. Retrain and compare on identical held-out bytes with consistent boundary rules.

Report bits per byte as total negative log likelihood in nats divided by ln 2 and then by the source byte count. Record the compute budget and effective context in bytes. Raw loss per token is not comparable when token boundaries change.

### Episode 14. Train, resume and generate

**14a. Run within a laptop budget.** Measure memory, throughput and validation loss on a short trial. Save model, optimizer, any scheduler, random state and data position. Under deterministic settings compare the next update after resuming with an uninterrupted run.

**14b. Separate sampling from evaluation.** Freeze model choices before final testing. Hold prompts and weights fixed while comparing greedy decoding, temperature, top-k and top-p. Explain why samples can change while the original model’s test loss stays fixed.

**Done.** Ship a checkpoint with its tokenizer, a reproducible generation command, the held-out score with its denominator and one explained failure. End the course here.

## Maintaining the roadmap

Edit this file first. Scene 05 reads the episode headings directly. After a roadmap change,
review the surrounding examples and run `python3 canvas/build_series_intro.py` to regenerate
the [intro canvas](canvas/series_intro.excalidraw).
