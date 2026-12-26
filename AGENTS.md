# Teaching and reviewing the series

Read [SERIES_PLAN.md](SERIES_PLAN.md) for scope and [RESEARCH_STANDARD.md](RESEARCH_STANDARD.md) for evidence. Preserve the learner's pace. Teach one small example or code chunk at a time, ask for a prediction and leave room for questions.

Follow [REVIEW_WORKFLOW.md](REVIEW_WORKFLOW.md) and [REVIEW_PROMPTS.md](REVIEW_PROMPTS.md) at two milestones.

1. When the learner starts a new episode, prepare and independently check the lesson before teaching it. Include the planned examples and reference implementation in the review.
2. Before committing an episode, test and review the finished materials, including examples added during teaching. Repeat checks affected by corrections.

Use Gemini Neon (High) via Antigravity as the sole independent reviewer at both milestones (`--model gemini-4-neon-high --effort high`). Codex evaluates the feedback and makes the final technical and editorial decisions. Record both milestones in the episode's REVIEW.md. Resume an existing review when continuing an episode. Ordinary questions and individual learning chunks do not trigger new reviews.

If Gemini is unavailable, report the gap and what was verified locally. Never present a local check as a Gemini review. Keep unrelated work private and respect the user's decisions on external sharing.
