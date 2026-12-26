"""Episode 05. Run the completed scalar engine and training checks."""


import math

class Value:
    def __init__(self, value, operation="", inputs=()):
        self.value = value
        self.grad = 0.0
        self.operation = operation
        self.inputs = inputs
        self._backward = lambda: None

    def __add__(self, other):
        out = Value(self.value + other.value, operation="+", inputs=(self, other))

        def _backward():
            self.grad += out.grad
            other.grad += out.grad

        out._backward = _backward
        return out

    def __mul__(self, other):
        out = Value(self.value * other.value, operation="*", inputs=(self, other))

        def _backward():
            self.grad += out.grad * other.value
            other.grad += out.grad * self.value

        out._backward = _backward
        return out

    def exp(self):
        out = Value(math.exp(self.value), operation="exp", inputs=(self,))

        def _backward():
            self.grad += out.grad * out.value

        out._backward = _backward
        return out

    def log(self):
        out = Value(math.log(self.value), operation="log", inputs=(self,))

        def _backward():
            self.grad += out.grad / self.value

        out._backward = _backward
        return out

    def backward(self):
        order = []
        visited = set()

        def build_order(node):
            if node in visited:
                return
            visited.add(node)

            for inp in node.inputs:
                build_order(inp)

            order.append(node)

        build_order(self)
        self.grad = 1.0
        for node in reversed(order):
            node._backward()


tokens = ["a", "n", "v", "END"]
target = tokens.index("n")


def loss_at(z):
    return math.log(sum(math.exp(x) for x in z)) - z[target]


def finite_difference(z, i, h=1e-5):
    plus = z.copy()
    minus = z.copy()
    plus[i] += h
    minus[i] -= h
    return (loss_at(plus) - loss_at(minus)) / (2 * h)


def check(z):
    a, n, v, end = nodes = [Value(x) for x in z]
    total = a.exp() + n.exp() + v.exp() + end.exp()
    loss = total.log() + Value(-1) * nodes[target]
    loss.backward()

    print("Token    Autograd    Numerical   Absolute error")
    for i, node in enumerate(nodes):
        estimate = finite_difference(z, i)
        error = abs(node.grad - estimate)
        print(f"{tokens[i]:5} {node.grad:11.6f} {estimate:12.6f} {error:14.2e}")
        assert error < 1e-8


rows = ["START", "a", "n", "v"]
columns = ["a", "n", "v", "END"]
pairs = []
for name in ["anna", "ava"]:
    previous = "START"
    for token in [*name, "END"]:
        pairs.append((rows.index(previous), columns.index(token)))
        previous = token
assert len(pairs) == 9


def mean_loss(table):
    total = Value(0.0)
    for i, t in pairs:
        scores = table[i]
        a, n, v, end = scores
        mass = a.exp() + n.exp() + v.exp() + end.exp()
        loss = mass.log() + Value(-1) * scores[t]
        total = total + loss
    return total * Value(1 / len(pairs))


def train_autograd(rate, steps, report):
    weights = [[0.0 for token in columns] for row in rows]
    # The last pass evaluates the final weights without another update.
    for step in range(steps + 1):
        table = [[Value(w) for w in row] for row in weights]
        loss = mean_loss(table)
        if step in report:
            print(f"{step:4}  {loss.value:.8f}")
            assert abs(loss.value - report[step]) < 1e-8
        if step == steps:
            return weights
        loss.backward()
        for i, row in enumerate(table):
            for j, w in enumerate(row):
                weights[i][j] -= rate * w.grad


def largest_gap(weights):
    counts = [[0 for token in columns] for row in rows]
    for i, t in pairs:
        counts[i][t] += 1
    gaps = []
    for row, observed in zip(weights, counts):
        masses = [math.exp(w) for w in row]
        for mass, count in zip(masses, observed):
            gaps.append(abs(mass / sum(masses) - count / sum(observed)))
    return max(gaps)


if __name__ == "__main__":
    a = Value(2)
    b = Value(3)
    c = a * b
    d = c * c
    y = d + c
    y.backward()
    print(a.grad, b.grad, c.grad)
    assert (a.grad, b.grad, c.grad, d.grad, y.grad) == (39, 26, 13, 1, 1)

    x = Value(2)
    c = x.exp()
    y = c * Value(3)
    y.backward()
    print("Incoming gradient", c.grad)
    print("Local derivative", c.value)
    print("Gradient at x", x.grad)
    assert c.grad == 3
    assert math.isclose(x.grad, 3 * math.exp(2))

    x = Value(2)
    c = x.log()
    y = c * Value(3)
    y.backward()
    print("Incoming gradient", c.grad)
    print("Local derivative", 1 / x.value)
    print("Gradient at x", x.grad)
    assert math.isclose(c.value, math.log(2))
    assert c.grad == 3
    assert x.grad == 1.5

    scores = [Value(0.0) for token in tokens]
    exps = [score.exp() for score in scores]
    total = exps[0] + exps[1] + exps[2] + exps[3]
    log_total = total.log()
    loss = log_total + (Value(-1) * scores[target])
    loss.backward()
    gradients = [score.grad for score in scores]
    print("Loss in nats", loss.value)
    print("Gradients", gradients)
    assert math.isclose(loss.value, math.log(4))
    assert gradients == [0.25, -0.75, 0.25, 0.25]

    zeros = [0.0] * 4
    print(finite_difference(zeros, target))
    check(zeros)
    check([math.log(p) for p in [0.10, 0.60, 0.20, 0.10]])

    print("Rate 0.09")
    slow = train_autograd(0.09, 10, {10: 1.31557714})

    print("Rate 0.9")
    reference = {0: 1.38629436, 1: 1.31364926, 2: 1.24986887,
                 10: 0.95215579, 100: 0.65565405, 1000: 0.61980871}
    learned = train_autograd(0.9, 1000, reference)

    later = train_autograd(0.9, 2000, {})
    for steps, weights, expected in [(1000, learned, 0.00775063805),
                                     (2000, later, 0.00382130084)]:
        gap = largest_gap(weights)
        print(f"{steps} updates, largest gap {gap:.8f}")
        assert abs(gap - expected) < 1e-8
