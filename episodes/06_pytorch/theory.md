# Episode 06 · PyTorch and mini-batches

## Nine predictions, sixteen weights

Episode 5 made a Python object for each scalar operation. On two names we could follow every path. On the full split a single forward pass produces 4,566,618 scores. Can we process them in groups without changing what the model learns?

### 6a   First reproduce a result you trust

Start with the chain rule, softmax and the mean negative log likelihood (NLL) from Episodes 3 to 5. Each input selects one row of scores. Count each next letter and one END per name. START is only an input. All losses in this guide use natural logs and report nats per prediction.

    anna     START   a   n   n   a       inputs
                 a   n   n   a   END     targets

    ava      START   a   v   a           inputs
                 a   v   a   END         targets

    rows       START  a  n  v       IDs  0  1  2  3
    columns        a  n  v  END     IDs  0  1  2  3

A tensor can hold one number, a vector, a matrix or more axes. W has shape (4, 4). W[1] removes the row axis and has shape (4,). W[[1]] keeps a row axis of length one. Predict the shape when we select the same row twice for a to n and a to v.

    W[[1, 1]]     (2, 4)      two uses of four shared scores
    W[x]          (9, 4)      nine rows of four scores
    W.grad        (4, 4)      one derivative per weight

Positions 1 and 6, counting from zero, use identical scores. They have different correct columns. Both uses send gradients back to the same four parameters.

### Scope and checks

The chain rule and expectation are general results. The five balls and squared loss are teaching examples. Sampling with replacement, CPU float64 and the rates are project choices. Check derivatives against NumPy and see REVIEW.md for the audit.

If you see 36 scores in the forward pass, how many numbers can training change independently? Only the 16 entries of W. Selecting a row twice creates two uses of its parameters.

## Which way should softmax run?

Each row asks one question. Given this input, which outcome comes next? Columns are competing outcomes. Rows are separate questions.

    scores = W[x]
    probs = scores.softmax(dim=1)
    selected = probs[torch.arange(len(y)), y]
    loss = -selected.log().mean()

At zero scores each of the four columns receives 1/4. Pairing each position with its target column selects nine probabilities. Averaging nine copies of -ln(1/4) gives one scalar, 1.386294. Try dim=0. Each column now sums to one, leaving only 4/9 in each row. Adding unrelated predictions would change the answer.

### Cross-entropy from a familiar average

Suppose the probabilities after a are q = [0.1, 0.6, 0.2, 0.1]. The four targets are n, END, v, END. Write the four losses and collect equal terms.

    mean NLL = -[ln(.6) + ln(.1) + ln(.2) + ln(.1)] / 4
             = -[.25 ln(.6) + .25 ln(.2) + .50 ln(.1)]

    observed p = [0, .25, .25, .50]
    H(p, q)    = -sum over j of p[j] * ln(q[j])

Cross-entropy is a probability-weighted average of losses. Here p is the observed distribution for this row. For the single observation a to n, p is [0, 1, 0, 0]. That leaves just -ln(.6). A one-hot vector records this observation without claiming that n always follows a.

### Pass scores to cross-entropy

F.cross_entropy(scores, y) takes raw scores, also called logits, and integer target IDs in our setup. It gives the mean NLL over the nine positions. Feeding probabilities applies a second normalization. A uniform row hides this bug. Try the unequal q above and the 0.6 becomes about 0.347.

## Keeping a finite loss finite

A computer stores only a limited range of numbers. Consider two logits, 0 and -1000, with the second one correct. What happens if we round the tiny probability to zero before taking its logarithm?

    s = torch.tensor([0., -1000.], dtype=torch.float64)

    s.softmax(0).log()     [0, -inf]
    s.log_softmax(0)       [0, -1000]

The true loss is about 1000. The first calculation loses the score when exp(-1000) underflows. In the second calculation the score survives outside the logarithm.

    log q[i] = log(exp(s[i]) / sum(exp(s)))
             = s[i] - log(sum(exp(s)))

    log q[1] = -1000 - log(1 + exp(-1000))
             approximately -1000

Rounding a tiny addition to zero here barely affects the answer. We take the logarithm of one instead of taking the logarithm of zero.

### What if the scores are huge?

For [1000, 1001], even the exponentials overflow. Subtract the largest score first. Multiplying numerator and denominator by the same positive factor leaves their ratio unchanged.

    m = max(s)
    z = s - m                          [-1, 0]
    log q[i] = z[i] - log(sum(exp(z)))

All shifted scores are at most zero and at least one equals zero. Their exponentials therefore sum to at least one. This combines both stability tricks. The notebook checks the extreme cases and verifies the log-softmax calculation against cross-entropy at zero and after an update.

### Check

Would using dim=0 for the two logits here contradict the previous page? These examples are vectors. Their only axis holds the competing outcomes. For a batch shaped (9, 4) that axis is dimension 1.

## Where did the gradient go?

For c = a times b and d = c squared plus c, set a = 2 and b = 3. The two uses of c in the square contribute 6 each and the direct use adds 1. That gives 13 for c, 39 for a and 26 for b.

    a = torch.tensor(2., requires_grad=True)
    b = torch.tensor(3., requires_grad=True)
    c = a * b
    c.retain_grad()
    (c * c + c).backward()

The inputs a and b are leaves. Their gradients accumulate in .grad. PyTorch uses the intermediate derivative even without retain_grad(). That call lets us inspect it afterwards. In the bigram model W needs gradients. The integer IDs only specify which entries to use.

### Repeated rows

For one prediction the chain rule gives probability minus a one-hot indicator. Follow the column n in the four uses of row a. What happens to their sum?

    targets                       n     END       v     END
    contribution for n         -.75    +.25    +.25    +.25
    contribution for END       +.25    -.75    +.25    -.75

    gradient for n       =  0 / 9
    gradient for END     = -1 / 9

All nine positions define our mean. Five make zero contribution to this row. The zero for n means the four contributions cancel. Changing other scores in that row can change the probability of n at the next step.

### From counting to a derivative

If an input appears r times among N predictions and target j follows it k times, the sum for that weight is r times its predicted probability minus k. For r greater than zero, factor out r.

    gradient = (r / N) * (predicted probability - k / r)

A rare input and an accurate prediction can both produce small gradients. Duplicating every example leaves both fractions unchanged. Row frequencies vary, so vocabulary size gives no fixed learning rate.

## One training step

What happens when we call backward twice on two fresh losses at unchanged weights? The notebook checks that the START to a gradient doubles from -1/6 to -1/3. A fresh graph leaves accumulated leaf gradients in place.

    W.grad = None
    scores = W[x]
    loss = F.cross_entropy(scores, y)
    loss.backward()
    with torch.no_grad():
        W -= 0.9 * W.grad

### Two kinds of accumulation

Keep the contributions of all uses of a weight within this step. Clear the previous step's gradient before backpropagation. Setting W.grad to None does that. When saving a reference for later comparison, clone the gradient so another accumulation cannot change the reference.

The update changes the leaf's values in place. Use no_grad to keep that change outside the graph. It leaves W ready for the next forward pass. It does not clear W.grad. The old loss still describes the old weights. To measure the effect now, evaluate again.

    a row before        0          0       0        0
    gradient            1/9        0       0       -1/9
    a row after        -0.1        0       0        0.1

### Checkpoint 6a

The notebook compares every entry with NumPy at zero and after one update. Double precision keeps rounding small for these checks. On the nine training predictions from anna and ava, the same rate of 0.9 reproduces Episodes 4 and 5.

    updates             0          1          1,000
    mean NLL      1.386294   1.313649       0.619809

### What gets expensive?

A full update on the names split processes 169,134 positions. Could we estimate the direction from a few hundred? First we need to distinguish a single estimate from its average over many possible draws.

## What does the average describe?

### 6b   Five balls in a bag

Write 2, 4, 6, 8 and 10 on five balls. Draw uniformly, replace the ball and mix before drawing again. Imagine earning the number on each ball. In 1,000 rounds you expect about 200 appearances of each value. The 2 ball contributes about 400 across those rounds, or 0.40 per round.

    contribution = (200 / 1000) * 2
    E[X] = .2 * 2 + .2 * 4 + .2 * 6 + .2 * 8 + .2 * 10 = 6

Expectation weights each possible result by its probability. The law of large numbers explains why the average of many independent draws from this fixed distribution tends to 6. A particular run can wander away before coming closer again.

### Change what a round pays

Draw twice with replacement, independently. Pay the average of the two numbers. Predict the most common payout. Each cell below is one equally likely ordered pair.

    first / second       2      4      6      8     10
              2          2      3      4      5      6
              4          3      4      5      6      7
              6          4      5      6      7      8
              8          5      6      7      8      9
             10          6      7      8      9     10

Five pairs pay 6 and only one pays 2. The mean of all 25 cells is still 6. The same operation works for any quantity we report. If a round pays the sum, the expected payout is 12.

### The link to gradients

Let the five numbers be contributions to one weight at fixed model weights. A batch containing 2 and 8 gives an estimate of 5. Its error is -1. Bias asks what the method gives on average over all possible batches. The average here equals the full gradient, so the method is unbiased.

## Why larger batches fluctuate less

Subtract 6 from each value in the bag. The deviations sum to zero for any spread. Squaring before averaging measures how far the values scatter.

    values            2     4     6     8    10
    deviations       -4    -2     0     2     4
    squared          16     4     0     4    16
    variance = E[(X - E[X])^2] = 40 / 5 = 8

The narrower bag [5, 5.5, 6, 6.5, 7] has the same mean and variance 0.5. In the two-draw table, the squared deviations from 6 sum to 100. Dividing by 25 gives 4. Why did doubling the batch size halve the variance?

### Two facts do the work

Scaling a variable by a scales its deviations by a, so variance scales by a squared. Independent variables have additive variances. To see why, subtract each mean, calling the centered values U and V.

    (U + V)^2 = U^2 + 2UV + V^2
    E[UV] = E[U] E[V] = 0       by independence and centering

Take independent uniform draws with replacement. Let G be one gradient entry for a randomly drawn position. Let M be its average across B draws. Hold the weights fixed.

    E[M]   = (B * E[G]) / B = full gradient entry
    Var(M) = (1 / B^2) * B * Var(G) = Var(G) / B

Linearity of expectation needs no independence. Independence makes the variance calculation work. Standard deviation is the square root of variance, in the original units. Quadruple B to halve that scale.

### Pause

If we update after each draw, do we still estimate the original gradient? Generally the weights change the numbers on the balls. At each step fresh draws estimate the gradient at the current weights. Taking more steps alone gives no guarantee of cleaner individual estimates.

## Why a noisy step can help

Stochastic gradient descent (SGD) updates weights with a random gradient estimate. For intuition, replace the real loss with L(w) = w squared. At w = 5 the full gradient is 10. Imagine equally likely estimates of -2 and 22. What happens at rate 0.1?

    gradient        new weight        new loss
         -2              5.2             27.04
         22              2.8              7.84
    full 10              4.0             16.00

Half the time we go the wrong way. The average new loss is 17.44, down from 25. The exact gradient gives the slope. The learning rate controls the distance moved. At rate 0.5 the full update lands at zero and either noisy update gives loss 36.

### Optional derivation

Let M be the random estimate and h the learning rate. At fixed w, E[M] = 2w. Expanding the definition of variance gives E[M^2] = Var(M) + E[M]^2. Here the average of the squares is 244 and the square of the average is 100.

    E[(w - h M)^2] = w^2 - 2 h w E[M] + h^2 E[M^2]
                   = (1 - 2h)^2 w^2 + h^2 Var(M)
                   = 16 + 1.44     at w = 5, h = 0.1

The first term is the loss after the full update. Its improvement of 9 exceeds the extra expected loss of 1.44. Halving h quarters that extra cost but also shrinks the useful step. At h = 0.05 expected loss is 20.61.

### Near the minimum

At w = 0.5 assume the same variance of 144 around the new mean of 1. With h = 0.1 expected loss rises from 0.25 to 1.60. At h = 0.005 it falls to 0.248625. This one-step result for a quadratic motivates trying smaller rates. It gives no convergence guarantee or exact noise formula for cross-entropy.

## Try three predictions at a time

Back to anna and ava. Pick positions [1, 6, 4]. They all use a, with targets n, v and END. Which weights move when we average just those three losses?

    order                         a       n       v     END
    sum of contributions        .75    -.25    -.25    -.25
    gradient after / 3          .25   -1/12   -1/12   -1/12
    updated row at rate .9    -.225    .075    .075    .075

No other row changes. The gradient for n is negative here even though its full gradient was zero. This is sampling noise. We do not need to calculate variance inside the training loop.

### A fair comparison

Use the same 1,000 batches of three for each run, freshly initialized weights and seed 42. For linear decay, interpolate from 0.9 on update 1 to 0.1 on update 1,000. Measure mean NLL on all nine positions after every update.

    rate         step 100    step 800   step 1,000   movement
    0.9          0.723367    0.623868    0.678577    0.011352
    0.1          0.933775    0.671245    0.653966    0.000470
    linear       0.718767    0.631410    0.626437    0.000924

Movement is the mean absolute change in full loss over the last 100 updates. It includes any trend. Decay started quickly and finished with the lowest loss of these three runs. Fixed 0.1 moved least near the end. One seed cannot establish a universal winner.

### What did the updates cost?

The mini-batch runs each used 3,000 training positions versus 9,000 for full batches. They also evaluated all nine after each update for this comparison. Counting positions alone cannot tell us elapsed time or how many updates another model will need. On the big split we evaluate every 500 updates.

## Freeze the model to measure noise

Use the bundled Episode 1 names. Sort unique spellings and shuffle whole names with Python seed 42. Split 80/10/10 before deriving the vocabulary from training. Leave test names aside. A name of length m contributes m letters and one END.

    training       23,595 names      169,134 predictions
    validation      2,949 names       21,141 predictions
    input IDs      START = 0, a = 1, ..., z = 26
    target IDs     a = 0, ..., z = 25, END = 26

Pick positions uniformly. If we first picked anna or ava equally and then one of its positions, each anna position would have probability 1/10 and each ava position 1/8. Our mean over positions requires 1/9 each.

### Two different averages

Freeze the 27 by 27 table at zero. Compute the full training gradient once. Draw 128 independent batches per size with replacement. Compare corresponding entries of the two gradient matrices, square their differences and average over 729 entries. This is mean squared error (MSE).

    mean MSE       score each batch, then average 128 errors
    MSE of mean    average 128 gradients, then score once

    batch size       mean MSE        MSE of mean
        16           8.26722e-5      5.32024e-7
       256           5.02831e-6      3.87948e-8

The first column of errors estimates the average variance of the gradient entries because each entry is unbiased. The second checks how close the average gets to the reference. Opposite errors can cancel before squaring.

### Checkpoint 6b

Increasing batch size sixteenfold predicts a factor of 16 in expected MSE. We observed 16.44. Finite samples fluctuate. The experiment supports the derivation. A single small error cannot prove unbiasedness. We made zero weight updates during this entire comparison.

## How close did SGD get to counts?

Reset the table and start a fresh PyTorch seed of 42. Draw 256 training positions per step and try a fixed learning rate of 5. Many rows receive a smaller fraction of the predictions than in the toy model. That can shrink updates and motivates testing a larger rate. We check the loss to judge this trial. The 27 outcomes start equally likely, so initial mean NLL is ln(27).

    updates       training        validation
          0       3.295837          3.295837
        500       2.491583          2.495119
      1,000       2.473606          2.476822
      2,000       2.465354          2.467109
      3,000       2.461887          2.463948

Each line scores all 169,134 training and 21,141 validation targets under the preceding split. Batch loss drives the update. Full training loss tracks fit. Validation loss checks generalization. We set a fixed budget here. Keep test data for final evaluation.

### The count model still leads

Episode 1 added 0.3 to each training count. For row a in the tiny example this turns [0, 1, 1, 2] into [0.3, 1.3, 1.3, 2.3]. Divide by 5.2 to give even unseen transitions positive probability. With 27 outcomes, eight validation positions have zero training count for their transition. Unsmoothed counts give infinite validation loss.

    validation mean NLL       add-0.3 counts     2.456622
                              learned table      2.463948
                              difference        +0.007326

The gap alone cannot separate smoothing from finite optimization and sampling noise. Recall the row gradient. For an observed input, the unrestricted training optimum in probability space is the unsmoothed frequency distribution. Softmax with finite real logits gives strictly positive probabilities. It can only approach a zero frequency in the limit.

### What would more training change?

Consider the last n in an and en. Both histories select the same row. More training can change that row but cannot give these histories different predictions. Episode 7 asks how to share learned features across longer contexts.

## Questions to take away

### Before you open the notebook again

1. A 4 by 4 table gives 36 scores. Why are there only 16 gradients to store for the parameters?

2. A mini-batch gradient is wrong for one entry. Does that show bias? What would you freeze to investigate?

3. Quadruple the batch size. What happens to the expected gradient, its variance and its standard deviation?

4. Why can an unused transition have a positive loss gradient? Could changing only the target frequencies change that gradient?

### Answers

1. Each prediction selects an existing row. Backward adds all paths into the same parameter entries.

2. Bias concerns the expected estimate. Freeze the weights, redraw positions and compare the average to the full gradient at those weights.

3. For independent uniform draws with replacement, the expected gradient stays fixed, variance falls to one quarter and standard deviation halves.

4. For an observed input, a target with zero count still receives positive softmax mass. Its row gradient entry is positive. Changing the target frequency changes the difference between prediction and observation.

### Sources

Goodfellow, Bengio and Courville, Deep Learning, chapter 3 on expectation and variance. https://www.deeplearningbook.org/contents/prob.html

Chapter 8 on mini-batch optimization. https://www.deeplearningbook.org/contents/optimization.html

PyTorch, graph construction and gradient modes. https://docs.pytorch.org/docs/2.16/notes/autograd.html

PyTorch, logits and reduction. https://docs.pytorch.org/docs/2.16/generated/torch.nn.CrossEntropyLoss.html

PyTorch, numerical stability. https://docs.pytorch.org/docs/2.16/generated/torch.nn.functional.log_softmax.html
