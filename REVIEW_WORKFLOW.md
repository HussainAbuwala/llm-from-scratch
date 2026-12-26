# Independent episode review

The [series plan](SERIES_PLAN.md) defines the lesson. The [research standard](RESEARCH_STANDARD.md) defines the evidence. Codex prepares the material, Gemini reviews it independently, and Codex decides which changes to make. The learner decides any change to curriculum scope.

## Before teaching

1. Read the intended checkpoints and the previous episode's results. Draft the motivating limitation, prerequisite recap, hand example, predicted outcome, code, likely failure and understanding check.
2. Run the small example and check its arithmetic. Give Gemini the draft, relevant sources and **only the pre-learning brief** alongside the common prompt. Keep the solution to the learner's exercise out of the first explanation.
3. Verify findings and revise the lesson before teaching. Record the outcome. Continue with small conversational steps. Capture any substantial new claims or examples for the final review.

## Before committing

1. Gather the actual guide, notebook, runnable code, exercises, README and any relevant supporting material. Run the lesson and all notebook cells in order with fresh state. Record commands, environment, numerical results and any checks that could not run.
2. Request a fresh review using the common prompt and **only the pre-commit brief**. Include local results for comparison. Leave prior verdicts out so the reviewer can reach an independent conclusion.
3. Resolve findings, rerun affected checks and regenerate changed deliverables. Verify that the PDF and notebook outputs reflect the final sources. Record remaining limitations. Before publication, verify code and tests from a clean checkout as required by the series plan.

Start both milestones with Episode 6. Episodes 1–5 remain complete and do not need retroactive reviews.

## Running the review

Use one fresh Antigravity session per milestone. Use Gemini Neon (High) with high reasoning for both reviews. Record the model ID and reasoning level. If unavailable, report the pending review without switching models. Send only authorized material. Work from a separate folder containing the two standards, the selected episode files and necessary baseline excerpts. Exclude credentials, unrelated drafts, private conversations, Git history and datasets unless specifically needed and authorized. Summarize teaching questions without sharing chat logs.

Check that `agy models` lists `gemini-4-neon-high`. Assemble the appropriate sections of [REVIEW_PROMPTS.md](REVIEW_PROMPTS.md) in `brief.md` and run the [Antigravity CLI](https://antigravity.google/docs/cli/reference/) from the isolated review folder.

```sh
agy --model gemini-4-neon-high --effort high --mode plan -p "$(cat brief.md)"
```

The reviewer provides feedback only. Keep edits and verification under Codex's control. Check the returned scope and model before logging a completed review. If access, authorization or evidence is missing, record what is pending and continue useful local checks. If the user chooses to proceed without the review, record that decision.

## Decisions and record

Investigate each finding against a derivation, test, source or stated learning objective. Resolve confirmed critical and major issues before teaching or committing the affected content. If a point is disputed, give the evidence for your decision. A preference alone does not require a rewrite.

Append a section to `episodes/<episode>/REVIEW.md` for each milestone. Keep the existing record intact. Use this template.

```md
## Pre-learning / Pre-commit

- Date, Gemini model and status
- Material reviewed, revision or draft identifier
- Independent checks, commands and results
- Misconception risk, assumed knowledge and readiness for the next topic
- Unverified items and residual risks

| Severity | Location and finding | Evidence | Codex decision and reason | Correction and retest |
|---|---|---|---|---|
```

Use **accepted** for confirmed issues, **rejected** for unsupported findings and **deferred** for valid, nonblocking future work. Name the intended checkpoint for deferred work. When no substantive issues were found, state that and keep the evidence and limitations.
