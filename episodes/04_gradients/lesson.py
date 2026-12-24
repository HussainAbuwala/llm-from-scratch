# %% [markdown]
# # Episode 04B · Teaching the name model to update itself
# Run one cell at a time. Python 3 and NumPy are enough. The final experiment
# compares what we learn using gradients with what we counted in Episode 01.
# ## 1 · Resume Episode 03 (guide pp. 13–15)
# This setup cell carries over five functions from episodes/03_weights/lesson.py.
# Run it once. Skip the definitions on the first read.

# %%
import numpy as np

START, END = '<START>', '<END>'
TRAIN = ['anna', 'ava']
np.set_printoptions(precision=5, suppress=True)

def vocabulary(names):
    characters = sorted(set(''.join(names)))
    if not characters:
        raise ValueError('Need at least one character in the training vocabulary')
    rows, columns = [START] + characters, characters + [END]
    return rows, columns, {s: i for i, s in enumerate(rows)}, {s: i for i, s in enumerate(columns)}

def encode(names, row_id, target_id):
    inputs, targets = [], []
    for name in names:
        previous = START
        for token in [*name, END]:
            inputs.append(row_id[previous])
            targets.append(target_id[token])
            previous = token
    if not inputs:
        raise ValueError('Need at least one name to score')
    return np.array(inputs, dtype=np.int64), np.array(targets, dtype=np.int64)

def softmax(scores):
    scores = np.asarray(scores, dtype=np.float64)
    shifted = scores - scores.max(axis=-1, keepdims=True)
    masses = np.exp(shifted)
    return masses / masses.sum(axis=-1, keepdims=True)

def log_softmax(scores):
    scores = np.asarray(scores, dtype=np.float64)
    if scores.ndim == 0 or scores.shape[-1] == 0 or not np.isfinite(scores).all():
        raise ValueError('Expected finite scores and at least one output')
    shifted = scores - scores.max(axis=-1, keepdims=True)
    return shifted - np.log(np.exp(shifted).sum(axis=-1, keepdims=True))

def nll(weights, inputs, targets):
    if len(targets) == 0:
        raise ValueError('Need at least one prediction')
    log_p = log_softmax(weights[inputs])
    return float(-log_p[np.arange(len(targets)), targets].mean())
# %% [markdown]
# ### Follow one prediction
# The second pair is a → n. Find its input row and target column.
# W stores 16 scores. W[x] gathers one row for each of the nine predictions.

# %%
rows, columns, row_id, target_id = vocabulary(TRAIN)
x, y = encode(TRAIN, row_id, target_id)
W = np.zeros((len(rows), len(columns)))
scores = W[x]
p = softmax(scores)
print('Rows', rows, 'Columns', columns)
print('Input IDs ', x)
print('Target IDs', y)
print('W', W.shape, 'W[x]', scores.shape)
print(rows[x[1]], '→', columns[y[1]], 'uses', p[1])
print('Mean loss', nll(W, x, y))

# %% [markdown]
# ## 2 · One derivative, two implementations (pp. 17–20 and 30)
# Use modest scores for this demonstration. The long version divides by the
# target probability and can fail for very small probabilities. Test every
# target on equal and unequal scores so symmetry cannot hide indexing errors.

# %%
def analytical(z, t):
    E = np.exp(z)
    D = E.sum()
    d_loss_dp = -1 / (E[t] / D)
    g = np.zeros_like(E)
    for j in range(len(z)):
        numerator_slope = E[t] if j == t else 0
        dp = (numerator_slope * D - E[t] * E[j]) / D**2
        g[j] = d_loss_dp * dp
    return g

def shortcut(probabilities, t):
    g = probabilities.copy()
    g[t] -= 1
    return g

print('Chain rule', analytical(scores[1], y[1]))
print('Shortcut  ', shortcut(p[1], y[1]))
for z in [scores[1], np.array([0.2, -0.7, 0.1, 0.8])]:
    for t in range(len(z)):
        np.testing.assert_allclose(analytical(z, t), shortcut(softmax(z), t))
print('All eight comparisons passed.')

# %% [markdown]
# ## 3 · From nine predictions to sixteen slopes (pp. 21–22)
# y contains column IDs. Subtracting one at those positions implements
# subtraction of the one-hot targets. Each repeated input adds to the same row.
# Divide by nine because our loss averages all nine predictions.

# %%
def backward(probabilities, inputs, targets):
    total = np.zeros((len(rows), len(columns)))
    for probs, i, t in zip(probabilities, inputs, targets):
        total[i] += shortcut(probs, t)
    return total / len(targets)

for k in np.flatnonzero(x == row_id['a']):
    print('a →', columns[y[k]], shortcut(p[k], y[k]))
gradient = backward(p, x, y)
print('Mean gradient')
print(gradient)
print('First END update', -0.9 * gradient[row_id['a'], target_id[END]])

# %% [markdown]
# ## 4 · Check all 16 entries with a small nudge (p. 24)
# This is a test. Keep it outside the training loop. Check again after moving
# away from all-zero weights. Each test makes 32 extra loss calls.

# %%
def check(weights, h=1e-5):
    exact = backward(softmax(weights[x]), x, y)
    numerical = np.zeros_like(weights)
    for index in np.ndindex(weights.shape):
        delta = np.zeros_like(weights)
        delta[index] = h
        plus = nll(weights + delta, x, y)
        minus = nll(weights - delta, x, y)
        numerical[index] = (plus - minus) / (2*h)
    np.testing.assert_allclose(exact, numerical, atol=1e-8, rtol=0)
    print('Largest difference', np.max(np.abs(exact - numerical)))

check(W)
check(W - 0.9 * gradient)

# %% [markdown]
# ## 5 · Update every weight together (pp. 22–23)
# Compute softmax on all four stored rows once, then gather the nine predictions.
# This uses 16 exponentials per step. Extra calls to nll are for reporting only.
# Compare the two rates after ten steps from identical starting weights.

# %%
def train(rate, steps, report=()):
    weights = W.copy()
    for step in range(steps):
        if step in report:
            print(step, round(nll(weights, x, y), 8))
        predictions = softmax(weights)[x]
        g = backward(predictions, x, y)
        weights -= rate * g
    return weights

for rate in [0.09, 0.9]:
    print('Rate', rate, 'loss after 10 steps', nll(train(rate, 10), x, y))
learned = train(0.9, 1000, report=[0, 1, 2, 10, 100])
print(1000, round(nll(learned, x, y), 8))
np.testing.assert_allclose(nll(train(0.9, 1), x, y), 1.31364926, atol=1e-8)

# %% [markdown]
# ## 6 · Back to counts (pp. 23 and 31)
# The counts below were never passed to train. Compare probabilities, since
# many different score rows produce the same distribution. Why is the learned
# probability for a → a still slightly positive? A finite softmax score has a
# positive exponential, even for a pair absent from the data.

# %%
counts = np.zeros_like(W)
for i, t in zip(x, y):
    counts[i, t] += 1
observed = counts / counts.sum(axis=1, keepdims=True)
predicted = softmax(learned)
print('Columns', columns)
for i, token in enumerate(rows):
    print(token, 'observed', observed[i], 'learned', predicted[i])
gap = np.max(np.abs(predicted - observed))
print("Largest gap after 1000 updates", gap)
later = softmax(train(0.9, 2000))
print("Largest gap after 2000 updates", np.max(np.abs(later - observed)))
np.testing.assert_allclose(later, observed, atol=0.005, rtol=0)
