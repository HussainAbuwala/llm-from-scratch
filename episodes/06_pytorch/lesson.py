# %% [markdown]
# # 06 · PyTorch and mini-batches
# Can a random sample tell us how to change 729 weights?
# Run from the episode folder or repository root. Pause before each prediction.
# Every loss below is mean negative log likelihood in nats per character prediction.
# START is input only. Each name contributes its letters and one END target.
#
# ## 6a · What survived the move from Value to tensors?
# Predict the derivative of c² + c with respect to c and a. Which intermediate
# derivative will we see if we explicitly retain it?
# %%
import random
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

torch.set_num_threads(1)
dtype = torch.float64
a = torch.tensor(2., requires_grad=True)
b = torch.tensor(3., requires_grad=True)
c = a * b
c.retain_grad()
(c * c + c).backward()
print("derivatives with respect to c, a, b", c.grad.item(), a.grad.item(), b.grad.item())
assert (c.grad, a.grad, b.grad) == (13, 39, 26)
# %% [markdown]
# Both uses in the square contribute 6 and the direct addition contributes 1.
# The leaf tensors a and b keep their gradients by default. Without retain_grad,
# the chain rule still uses the intermediate derivative. Try removing that call
# and inspecting c.grad instead of running the assertion.
#
# ## One table, nine predictions
# Input order is START, a, n, v. Output order is a, n, v, END.
# Trace anna and ava by hand. Which input ID appears four times?
# %%
x = torch.tensor([0, 1, 2, 2, 1, 0, 1, 3, 1])
y = torch.tensor([0, 1, 1, 0, 3, 0, 2, 0, 3])


def table(size):
    return torch.zeros((size, size), dtype=dtype, requires_grad=True)


W = table(4)
print("parameters", W.numel(), "initial gradient", W.grad)
print("one row", W[1].shape, "list of one", W[[1]].shape)
# %% [markdown]
# Predict the shape of W[x]. Are positions 1 and 6 allowed to have different
# targets even though they use the same row? Which dimension must sum to one?
# %%
scores = W[x]
print("scores", scores.shape, "targets at 1 and 6", y[[1, 6]])
assert scores.shape == (9, 4) and W.numel() == 16
assert torch.equal(scores[1], scores[6]) and x[1] == x[6] == 1
probs = scores.softmax(dim=1)
wrong = scores.softmax(dim=0)
print("first row sums, correct and wrong", probs[0].sum().item(), wrong[0].sum().item())
torch.testing.assert_close(probs.sum(1), torch.ones(9, dtype=dtype))
assert not torch.allclose(wrong.sum(1), probs.sum(1))
# %% [markdown]
# Across nine examples the wrong axis gives 1/9 per entry, hence only 4/9 per row.
# Each row needs a distribution over its four possible next tokens.
# Predict the loss when each correct token gets probability 1/4.
# %%
positions = torch.arange(len(y))
# Pair each position with its own target, e.g. position 6 with column 2.
target_probs = probs[positions, y]
manual = -target_probs.log().mean()
stable = -scores.log_softmax(dim=1)[positions, y].mean()
loss = F.cross_entropy(scores, y)
print("correct probabilities", target_probs.detach())
print("mean loss", loss.item(), "shape", loss.shape)
torch.testing.assert_close(manual, loss)
torch.testing.assert_close(stable, loss)
# %% [markdown]
# ## Two failure cases
# Why might the all-zero table hide a second softmax? Try unequal probabilities.
# Then predict what happens if a probability rounds to zero before taking its log.
# %%
q = torch.tensor([.1, .6, .2, .1], dtype=dtype)
# At zero logits even the mistaken call gives the same loss value.
torch.testing.assert_close(F.cross_entropy(probs, y), loss)
print("second softmax", q.softmax(0))
assert not torch.allclose(q, q.softmax(0))
s = torch.tensor([0., -1000.], dtype=dtype)
print("separate", s.softmax(0).log(), "combined", s.log_softmax(0))
assert torch.isneginf(s.softmax(0).log()[1]) and s.log_softmax(0)[1] == -1000
large = torch.tensor([1000., 1001.], dtype=dtype)
raw = large.exp()
print("naive exponentials", raw, "naive probabilities", raw / raw.sum())
assert torch.isinf(raw).all() and torch.isnan(raw / raw.sum()).all()
torch.testing.assert_close(large.softmax(0), (large - large.max()).softmax(0))
# %% [markdown]
# ## Can we reproduce all 16 gradients?
# For the a to n weight, add -0.75 and three contributions of +0.25.
# Divide by nine. Why does zero here tell us so little about how often a occurs?
# %%
def numpy_gradient(weights, inputs, targets):
    rows = inputs.numpy()
    z = weights.detach().numpy()[rows]
    masses = np.exp(z - z.max(axis=1, keepdims=True))
    errors = masses / masses.sum(axis=1, keepdims=True)
    errors[np.arange(len(rows)), targets.numpy()] -= 1
    result = np.zeros(tuple(weights.shape))
    np.add.at(result, rows, errors / len(rows))  # Accumulate repeated IDs.
    return result


W.grad = None
loss.backward()
first = W.grad.clone()
print(first)
np.testing.assert_allclose(first.numpy(), numpy_gradient(W, x, y), atol=1e-14)
assert abs(first[1, 1]) < 1e-14
# %% [markdown]
# Predict a failure. A fresh forward pass at the same weights creates a new graph.
# Will that also reset W.grad? Save a copy before testing.
# %%
F.cross_entropy(W[x], y).backward()
torch.testing.assert_close(W.grad, 2 * first)
print("START gradient before and after", first[0, 0].item(), W.grad[0, 0].item())
W.grad = None
# %% [markdown]
# ## A full training loop
# Start fresh. Clear once per step, differentiate the mean, then update outside
# the graph. Will reading the old loss after the update give a new value?
# %%
def gradient(weights, inputs, targets):
    weights.grad = None
    batch_loss = F.cross_entropy(weights[inputs], targets)
    batch_loss.backward()
    return weights.grad.clone()


@torch.no_grad()
def evaluate(weights, inputs, targets):
    return F.cross_entropy(weights[inputs], targets).item()


def update(weights, inputs, targets, rate):
    g = gradient(weights, inputs, targets)
    with torch.no_grad():
        weights -= rate * g


W = table(4)
checkpoints = {0: evaluate(W, x, y)}
for step in range(1, 1001):
    update(W, x, y, .9)
    if step in (1, 10, 100, 1000):
        checkpoints[step] = evaluate(W, x, y)
    if step == 1:
        np.testing.assert_allclose(gradient(W, x, y).numpy(), numpy_gradient(W, x, y),
                                   atol=1e-14, rtol=0)
        torch.testing.assert_close(F.cross_entropy(W[x], y),
                                   -W[x].log_softmax(1)[positions, y].mean())
for step, value in checkpoints.items():
    print(f"{step:4d} updates   toy train {value:.6f}")
np.testing.assert_allclose([checkpoints[i] for i in (0, 1, 1000)],
                           [1.386294, 1.313649, .619809], atol=5e-7, rtol=0)
# %% [markdown]
# ## 6b · What changes when three predictions drive the update?
# Use positions 1, 6 and 4. All inputs are a. Which rows should change?
# %%
mini = table(4)
i = torch.tensor([1, 6, 4])
update(mini, x[i], y[i], .9)
print("gradient", mini.grad, "updated table", mini.detach(), sep="\n")
assert mini[[0, 2, 3]].count_nonzero() == 0
torch.testing.assert_close(mini[1], torch.tensor([-.225, .075, .075, .075], dtype=dtype))
# %% [markdown]
# ## Freeze the weights or update them?
# In this hand example each number represents one prediction's gradient for one
# weight. Enumerate the 25 equally likely ordered pairs. Predict the variance of
# their averages before running. For a population use the mean squared deviation.
# %%
balls = torch.tensor([2., 4., 6., 8., 10.], dtype=dtype)
# None inserts an axis. Adding a (5, 1) column to a (1, 5) row forms all pairs.
# correction=0 divides by the population size since we listed every outcome.
pairs = (balls[:, None] + balls[None, :]) / 2
print(pairs)
for values in (balls, pairs):
    print("mean", values.mean().item(), "variance", values.var(correction=0).item())
assert pairs.mean() == balls.mean() == 6
assert pairs.var(correction=0) == balls.var(correction=0) / 2 == 4
# %% [markdown]
# Optional check from the guide. At w=5 the true slope of w² is 10. Two equally
# likely estimates are -2 and 22. Can one step hurt even if the average improves?
# %%
estimates = torch.tensor([-2., 22.], dtype=dtype)
for rate in (.1, .05, .5):
    outcomes = (5 - rate * estimates).square()
    predicted = (1 - 2 * rate)**2 * 25 + rate**2 * estimates.var(correction=0)
    torch.testing.assert_close(outcomes.mean(), predicted)
    print(f"rate {rate}   losses {outcomes[0]:.4f}, {outcomes[1]:.4f}   mean {predicted:.4f}")
# %% [markdown]
# ## Same batches, three learning rates
# Predict which run starts fastest and which fluctuates least at the end.
# A seed belongs outside the loop. Re-seeding before every draw repeats a batch.
# Measure all nine targets after each step here to diagnose this tiny example.
# %%
def draw(n, size, rng):
    return torch.randint(0, n, (size,), generator=rng)


rng = torch.Generator().manual_seed(42)
batches = [draw(len(x), 3, rng) for _ in range(1000)]
assert not torch.equal(batches[0], batches[1])
print("rate      step 100   step 800  step 1000   mean absolute change, last 100")
for schedule in ("0.9", "0.1", "linear"):
    toy = table(4)
    history = [evaluate(toy, x, y)]
    for k, i in enumerate(batches):
        rate = .9 - .8 * k / 999 if schedule == "linear" else float(schedule)
        update(toy, x[i], y[i], rate)
        history.append(evaluate(toy, x, y))
    movement = np.abs(np.diff(history[-101:])).mean()
    print(f"{schedule:7s} {history[100]:10.6f} {history[800]:10.6f}"
          f" {history[-1]:10.6f} {movement:14.6f}")
# %% [markdown]
# In this run decay combines fast early progress with less movement than fixed 0.9.
# A fixed 0.1 moves even less late in training. One seed cannot rank schedules in general.
# Counting training positions, 1,000 updates cost 3,000 vs 9,000. Monitoring adds work.
#
# ## All names · split before making pairs
# With replacement is our choice. Another option is to shuffle once per epoch
# and visit each position once before reshuffling.
# Why would sampling a name first and then a position favor short names?
# %%
base = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
root = next(p for p in (base, *base.parents) if (p / "episodes/01_names/data/names.txt").is_file())
names = sorted(set((root / "episodes/01_names/data/names.txt").read_text().splitlines()))
random.Random(42).shuffle(names)
cut = int(.8 * len(names))
train = names[:cut]
val = names[cut:int(.9 * len(names))]
assert set(train).isdisjoint(val)
chars = sorted(set("".join(train)))
input_id = {t: i for i, t in enumerate(["START"] + chars)}
target_id = {t: i for i, t in enumerate(chars + ["END"])}


def encode(split):
    inputs, targets = [], []
    for name in split:
        tokens = ["START", *name, "END"]
        for current, following in zip(tokens, tokens[1:]):
            inputs.append(input_id[current])
            targets.append(target_id[following])
    return torch.tensor(inputs), torch.tensor(targets)


xt, yt = encode(train)
xv, yv = encode(val)
V = len(target_id)
assert (len(train), len(val), len(yt), len(yv), V) == (23595, 2949, 169134, 21141, 27)
for inputs, targets, split in ((xt, yt, train), (xv, yv, val)):
    assert (inputs == 0).sum() == (targets == V - 1).sum() == len(split)
    print(len(split), "names", len(targets), "scored positions")
print("anna", encode(["anna"]))
assert .5 / 5 < 1 / 9 < .5 / 4
# %% [markdown]
# Each position in anna would get probability 1/10 and each in ava 1/8.
# Drawing from all positions gives each 1/9. On the big split use 1/169134.
#
# ## Fixed weights · does 16 times the batch size help?
# Compare the MSE of the average gradient with the average of individual MSEs.
# Predict the ratio of the latter at sizes 16 and 256. No updates here.
# %%
W = table(V)
full = gradient(W, xt, yt)
assert full.shape == (27, 27)
rng = torch.Generator().manual_seed(42)
errors = []
for size in (16, 256):
    samples = []
    for _ in range(128):
        i = draw(len(yt), size, rng)
        samples.append(gradient(W, xt[i], yt[i]))
    draws = torch.stack(samples)
    mean_error = (draws.mean(0) - full).square().mean()
    individual = (draws - full).square().mean(dim=(1, 2))
    errors.append(individual.mean().item())
    print(f"B={size:3d}   MSE of mean {mean_error:.6g}   mean MSE {errors[-1]:.6g}")
assert W.count_nonzero() == 0
print(f"mean MSE ratio {errors[0] / errors[1]:.2f}")
# %% [markdown]
# ## Train on the bundled names
# Reset the generator so that changing the preceding experiment cannot change
# training. Some rows receive a smaller share of examples, so try a larger rate.
# Rate 5 is a trial. Predict the initial loss and the train/validation gap.
# %%
W = table(V)
rng = torch.Generator().manual_seed(42)
initial = evaluate(W, xt, yt)
np.testing.assert_allclose(initial, np.log(V))
print("updates   train       validation")
print(f"{0:7d}   {initial:.6f}    {evaluate(W, xv, yv):.6f}")
for step in range(1, 3001):
    i = draw(len(yt), 256, rng)
    update(W, xt[i], yt[i], 5.)
    if step % 500 == 0:
        train_loss = evaluate(W, xt, yt)
        val_loss = evaluate(W, xv, yv)
        print(f"{step:7d}   {train_loss:.6f}    {val_loss:.6f}")
assert train_loss < initial and val_loss < initial
# %% [markdown]
# ## Count reference · which method won on validation?
# Each pair occupies one bin at input ID times V plus target ID. Adding 0.3
# gives every transition positive mass. Normalize each input row separately.
# %%
counts = torch.bincount(xt * V + yt, minlength=V * V).reshape(V, V).double()
unseen = (counts[xv, yv] == 0).sum().item()
print("validation positions with unseen transitions", unseen)
assert unseen == 8
smoothed = counts + .3
p = smoothed / smoothed.sum(dim=1, keepdim=True)
baseline = -p[xv, yv].log().mean().item()
print(f"validation nats per prediction   counts {baseline:.6f}   SGD {val_loss:.6f}")
print(f"SGD minus counts {val_loss - baseline:+.6f}")
np.testing.assert_allclose(baseline, 2.456622, atol=5e-7, rtol=0)
# %% [markdown]
# ## Check your understanding
# 1. Why can validation favor counts when the learned model has 729 parameters?
# 2. What changes if you train longer on this table? Can it distinguish an from en
#    when predicting the character after n?
# 3. Repeat the noise experiment at size 64. Predict its mean MSE relative to 16.
#
# **Answers.** Both models see one previous token. Smoothing changes the count
# probabilities and finite SGD may leave optimization error. This comparison cannot
# isolate the cause. More steps can change probabilities but both histories still
# select the same n row. At fixed weights, independent draws predict one quarter
# of the mean MSE. Leave the test set untouched.
