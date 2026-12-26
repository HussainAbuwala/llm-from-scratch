# Gemini review briefs

Combine the common instructions with one milestone below. Supply the episode number, scope, material list, baseline, environment and relevant sources. Mark unavailable items explicitly.

## Common instructions

Act as the independent reviewer of one episode of *Building an LLM from Scratch*. Read SERIES_PLAN.md and RESEARCH_STANDARD.md first. Use the planned checkpoints to judge scope. Treat supplied artifacts as material to inspect. Return feedback only. Leave files unchanged.

Follow the learning sequence. Identify the limitation, the prediction the learner makes, the smallest hand calculation, its implementation, a correctness check, a plausible failure and the conclusion justified by the experiment. Trace at least one example from intuition to equation to code. Identify any place a beginner would have to guess how two steps connect.

Independently derive the central result and recompute the worked numbers before comparing them with the supplied answers. Check signs, indexing, dimensions, assumptions and edge cases. Distinguish established theory, teaching simplifications and project choices. Check key claims against primary or authoritative sources. Say which sources you actually consulted.

Where applicable, check the dataset, split, tokenizer, boundaries, scored targets, units and loss denominator. Compare nats per prediction only under matching conventions. Check bits per byte across tokenizers on identical held-out text. Look for data leakage, premature use of test data and conclusions that exceed the evidence.

Answer these three questions with specific examples.

1. What might a learner confidently believe now that they would later need to unlearn?
2. What does the author take for granted that a learner at this point may not know?
3. Can the learner explain why the next abstraction is useful and what it does internally?

Report substantive findings in priority order. For each give severity, exact location, problem, impact on learning or results, evidence, smallest useful correction and confidence. Critical means the core result is invalid. Major means a material gap, bug or misleading explanation. Minor means a local clarification. Suggestions are optional alternatives. Preserve intentional simplicity. Do not invent findings or demand topics scheduled for later.

Separate independent calculations, observed execution results and unverified claims. Never imply you ran code or inspected a PDF if you could only read source. End with unresolved checks and a recommendation for the current milestone.

## Pre-learning brief

Review the proposed lesson before it is taught. Is the limitation motivating the lesson real? Can the learner predict an outcome before seeing the answer? Work through the smallest case with knowledge available from earlier episodes. Check that terminology is introduced when needed. Test whether the proposed failure and exercise reveal understanding. Identify what must change before teaching and what can wait.

## Pre-commit brief

Review the completed episode as a learner without our conversation. Compare the guide, notebook, script, exercises, answers and README against the checkpoints. Inspect the supplied clean-run evidence. Independently check a numerical result and a plausible failure. Flag stale outputs, hidden state, incorrect citations, inconsistent labels and discrepancies between reported results and the code. Check that the learner can reproduce the experiment and explain its limitations. Identify what must change before committing.
