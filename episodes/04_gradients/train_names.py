"""Episode 04 practice. Run with Python 3 and NumPy."""
import numpy as np

inputs = ["START", "a", "n", "v"]
outputs = ["a", "n", "v", "END"]
pairs = []
for name in ["anna", "ava"]:
    tokens = ["START", *name, "END"]
    pairs.extend(zip(tokens, tokens[1:]))

x = np.array([inputs.index(left) for left, right in pairs])
y = np.array([outputs.index(right) for left, right in pairs])
targets = np.eye(4)[y]  # One row per observation
W = np.zeros((4, 4))
learning_rate = 0.9
np.set_printoptions(precision=6, suppress=True)

def forward(weights):
    # Compute all four rows once. Subtracting the row maximum keeps exp stable.
    shifted = weights - weights.max(axis=1, keepdims=True)
    log_probs = shifted - np.log(np.exp(shifted).sum(axis=1, keepdims=True))
    losses = -log_probs[x, y]
    return np.exp(log_probs), losses.mean()

def backward(probs):
    # Each observation contributes only to the row selected by its input.
    individual = probs[x] - targets
    total = np.zeros_like(probs)
    for row, contribution in zip(x, individual):
        total[row] += contribution
    return total / len(pairs)

def check_gradient(weights, gradient):
    # Verify each entry by changing just one score in both directions.
    h = 1e-5
    numerical = np.zeros_like(weights)
    for index in np.ndindex(weights.shape):
        delta = np.zeros_like(weights)
        delta[index] = h
        plus = forward(weights + delta)[1]
        minus = forward(weights - delta)[1]
        numerical[index] = (plus - minus) / (2*h)
    np.testing.assert_allclose(gradient, numerical, atol=1e-8, rtol=0)
    print("Largest gradient check error", np.max(np.abs(gradient - numerical)))

print("Rows", inputs, "Columns", outputs)
for step in range(1001):
    probs, loss = forward(W)
    if step in (0, 1, 2, 10, 100, 1000):
        print(f"After {step} updates, average loss = {loss:.8f}")
    if step == 1000:
        print("Final probabilities", probs, sep="\n")
        break
    grad = backward(probs)
    if step in (0, 1):
        print("Weights", W, "Probabilities", probs, "Gradient", grad, sep="\n")
        check_gradient(W, grad)
    if step == 0:
        for pair, contribution in zip(pairs, probs[x] - targets):
            print(pair, contribution)
    W -= learning_rate * grad
