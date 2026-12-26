# Episode 05 · Autograd from scratch

## Who applies the chain rule?

Episode 4 already calculated gradients automatically. We derived a shortcut for one loss and wrote a function that evaluated it. What happens if we change the equation?

### A small change to the model

    u = a * b + a          du/da = b + 1
    y = u * u              dy/da = 2u times (b + 1)

The derivative we wrote for u still works inside the new calculation. We need a way to tell it how strongly the final answer depends on u. That number is the incoming gradient.

### Read a gradient as a question

Take x = 2, z = 3, d = x times z and y = 5 times d. At d, ask how much y changes per unit change in d. The answer is 5. At x, ask how much d changes per unit change in x. The answer is z, which is 3.

    x = 2  --->  d = 6  --->  y = 30
             x3          x5

    dy/dx = (dy/dd) times (dd/dx) = 5 times 3 = 15
    dy/dz = (dy/dd) times (dd/dz) = 5 times 2 = 10

We reuse the incoming gradient of 5 for both inputs. Reverse-mode automatic differentiation does this systematically for a scalar output. It evaluates derivatives at the current numbers. It never needs to write a simplified symbolic formula.

### Before you start

Review the chain rule, softmax and mean negative log likelihood from Episode 4. The coding examples use Python classes, functions and lists. Work through pages 2 and 3 before opening the notebook.

## Why do the contributions add?

Set a = 2 and b = 3. Predict the slope of y with respect to a before tracing the graph.

    c = a * b       6
    d = c * c      36
    y = d + c      42

### One number, three uses

Changing c changes both inputs of the multiplication and the direct input to the addition. To isolate each effect, hold the other input fixed for a moment.

    Use of c                     Contribution to c.grad
    Direct input to y            1
    Left input to d              1 times 6
    Right input to d             1 times 6
    Total                        13

Why add them? Increase c by h everywhere. The square changes by 6h + 6h + h² and the direct term changes by h. Divide the combined change by h. The slope is 13 + h, which approaches 13 as h approaches zero.

### Wait until all three contributions arrive

    Operation       a.grad   b.grad   c.grad   d.grad   y.grad
    Seed                 0        0        0        0        1
    y = d + c            0        0        1        1        1
    d = c * c            0        0       13        1        1
    c = a * b           39       26       13        1        1

If we process c immediately after y, only the direct contribution has arrived. We would send 3 to a and 2 to b. Updating c.grad later cannot fix either number if we have already run its backward function once.

## How a number remembers its inputs

Each Value stores a number, a gradient that starts at zero, and a tuple of input objects. The operation label helps us inspect the graph. Removing that label would leave the mathematics unchanged.

### Save the rule now, run it later

    def __mul__(self, other):
        out = Value(self.value * other.value,
                    operation="*", inputs=(self, other))

        def _backward():
            self.grad += out.grad * other.value
            other.grad += out.grad * self.value

        out._backward = _backward
        return out

The inner function is a closure. It remembers the three objects and reads out.grad when called. Adding parentheses to the assignment would run the function before the incoming gradient was ready.

### Discover the execution order

    def build_order(node):
        if node in visited:
            return
        visited.add(node)
        for inp in node.inputs:
            build_order(inp)
        order.append(node)

Start with an empty set and list. Calling build_order(y) visits the inputs first and appends a, b, c, d, y. Set y.grad to 1 and call each local function in reverse order. Leaves have an empty function.

The visited set lists c once. The multiplication still has two input positions, both pointing to c. Each position contributes once. In the notebook, inspect d.inputs[0] is d.inputs[1] to see why.

## Where does the shortcut come from?

Each local function multiplies its incoming gradient g by the slope for each input. The four rules below cover this lesson.

    Output            Contribution to x    Contribution to z
    x + z             g                    g
    x * z             g times z            g times x
    exp(x)            g times exp(x)
    ln(x)             g / x     (x > 0)

For exp, the output already holds the slope. For log, divide by the input. As a check, trace ln(exp(2)) backwards. The factors 1/exp(2) and exp(2) cancel.

### Follow one next-character prediction

For the transition a to n, call the four scores A, N, V and E. Softmax divides each exponential by their sum T. The target probability is exp(N)/T.

    T = exp(A) + exp(N) + exp(V) + exp(E)
    L = -ln(exp(N) / T)
      = ln(T) - ln(exp(N))
      = ln(T) - N

Along the path from A through exp, the sum and log, the backward multipliers are 1/T, 1 and exp(A). Their product is exp(A)/T, exactly the probability of a.

N also has a direct path through subtraction. Writing the subtraction as addition of -1 times N gives an extra contribution of -1. The two paths meet at the same score object.

    Token                 a       n       v       END
    Through log         .25     .25     .25       .25
    Direct path           0      -1       0         0
    Gradient            .25    -.75     .25       .25

These numbers assume four zero scores. With probabilities .10, .60, .20 and .10, the same rules give .10, -.40, .20 and .10. The engine never calls the Episode 4 shortcut.

## Nine predictions share one table

We train on the names anna and ava. START provides the initial context and END is a scored target. Each arrow below contributes one loss.

    START -> a -> n -> n -> a -> END       5 predictions
    START -> a -> v -> a -> END            4 predictions

    Index        0        1        2        3
    Input row    START    a        n        v
    Target       a        n        v        END

The pair (0, 0) means START to a. The pair (2, 1) means n to n. Read the two indices against different lists. The row selects four scores. We need them all for the denominator, even when we know the target.

### Trace the four predictions after a

All four use the same four Value objects. At zero weights, each prediction assigns probability 0.25 to every outcome. First write the contributions before averaging.

    Target          a         n         v       END
    n             .25      -.75       .25       .25
    END           .25       .25       .25      -.75
    v             .25       .25      -.75       .25
    END           .25       .25       .25      -.75
    Sum             1         0         0        -1
    Gradient      1/9         0         0      -1/9

### Why divide by nine instead of four?

Our objective averages all nine losses. Multiplication by 1/9 sends that factor to the sum. Every addition passes it on unchanged. The other five predictions use different rows and contribute zero to this row.

At rate 0.9, subtracting the scaled gradients from zero gives weights [-0.1, 0, 0, 0.1]. The new denominator is about 4.010008. Even the two unchanged scores now have probabilities slightly below 25%.

## One backward call per update

Follow Step 8 in the notebook. The weights list holds ordinary numbers across training steps. Each step gives those numbers fresh Value objects.

    table = [[Value(w) for w in row] for row in weights]
    loss = mean_loss(table)
    loss.backward()

    for i, row in enumerate(table):
        for j, w in enumerate(row):
            weights[i][j] -= rate * w.grad

### What persists?

Within a step, sharing lets all nine losses contribute to one gradient table. Between steps, rebuilding the graph prevents old gradients from carrying over. The last pass reports the loss without another update.

### Check against Episode 4

Mean training NLL in nats per prediction, over the same nine targets. Both methods start at zero weights and use full-batch gradient descent at rate 0.9.

    Updates          Hand-derived          Scalar autograd
          0             1.38629436               1.38629436
          1             1.31364926               1.31364926
         10             0.95215579               0.95215579
        100             0.65565405               0.65565405
      1,000             0.61980871               0.61980871
      2,000             0.61795554               0.61795554

The largest absolute gap from unsmoothed training frequencies falls from 0.007751 after 1,000 updates to 0.003821 after 2,000. A finite softmax score always has positive mass in exact arithmetic, even for an unseen pair such as a to a.

The counts describe the training set. Matching them tests the implementation. It tells us nothing yet about performance on new names.

## Check the engine yourself

### Change one number at a time

Keep the other scores fixed. For each score, evaluate the same loss with an increase and a decrease of h. The two points are 2h apart.

    slope = (loss_at(plus) - loss_at(minus)) / (2 * h)

Step 7b uses h = 0.00001 and checks four scores on each of two examples. The largest absolute difference from autograd was below 0.00000000001 in our run. Unequal scores can reveal indexing mistakes hidden by the uniform example.

### Try a different graph

    a = 2         b = 3
    c = a * b     d = a + c
    e = c * d     y = e + a

Which two operations contribute to c.grad? Why must we wait for both? Cover the next paragraph and predict a.grad and b.grad.

The product e contributes 8 to c and 6 to d. The addition d passes 6 to both a and c. That gives c.grad = 14. The three contributions to a are 1 + 6 + 42 = 49. The gradient at b is 14 times 2 = 28.

### Limits of this teaching engine

Use one backward call per fresh graph. Keep inputs unchanged between passes. Operations expect scalar Value objects, log needs a positive input, and the direct exponential can overflow for large scores. Recursive traversal is suited to small graphs.

### Further reading

Baydin et al., Automatic Differentiation in Machine Learning, section 3.2 (JMLR, 2018). https://www.jmlr.org/papers/v18/17-468.html

Goodfellow, Bengio and Courville, Deep Learning, section 6.5 (2016). https://www.deeplearningbook.org/contents/mlp.html
