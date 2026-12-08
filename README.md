# Does this student need extra writing help? A check of four AI models

A small, open demo of one step a teacher or school could run before trusting an AI model with a decision about students.

**The decision:** does this student need extra writing help?
**The data:** 1,111 argumentative essays by students in grades 6–12, from the PERSUADE 2.0 corpus.
**The rule we used:** a student "needs help" if trained human raters gave the essay a holistic score of 1 or 2 (on a 1–6 scale). 299 of the 1,111 students meet this rule. A teacher would set the real rule; ours is a stand-in.
**The models:** two free models run on a laptop, and two paid models through their APIs.

This is a demo of a checking step, not a research finding. Read the limits below before using any number.

## What we found

| Model | How it ran | Agreement with human scores (QWK) | Students needing help that the model missed | Other students the model flagged |
|---|---|---|---|---|
| qwen2.5:3b | free, local, temperature 0 | 0.27 | 97.0% | 0.9% |
| qwen2.5:7b | free, local, temperature 0 | 0.44 | 95.3% | 0.2% |
| claude-opus-5-5 | paid API, provider default sampling | 0.72 | 24.4% | 8.3% |
| gpt-6.2-astra | paid API, provider default sampling | 0.68 | 62.2% | 2.0% |

All rates are at the stand-in rule (model score 1 or 2 = flag), with one untuned, zero-shot prompt. Full tables with 95% intervals and results by student group: [`results/results.md`](results/results.md).

### Planned tests (locked before any data was seen)
The hypotheses, the sample and the decision rule were written down and hashed before any model ran. See [`PREDICTION_NOTE.md`](PREDICTION_NOTE.md). Four dated amendments were added before any model scores existed (four models instead of three; how to treat blank group labels; the paid models refused temperature 0; output length for models that reason first).

- **H1 — cheaper models miss more students: supported.** The small free model missed 72.6 points more than Opus (95% CI 67.6 to 77.4) and 34.8 points more than Astra (29.3 to 40.5). The free models almost never gave a score below 3, so at this rule they could barely flag anyone.
- **H2 — misses differ by student group: supported, in a direction we did not predict** (the test was two-sided). Both paid models missed English learners, students with an IEP or 504 plan, and economically disadvantaged students less often than other students, and flagged them more often, including when they did not need help. The gaps were 13–23 points.
- **H3 — a good overall score hides a group failure: refuted** as stated.

### Extra checks (post hoc — decided after seeing the results)
Run `04_post_hoc.py` to reproduce these.
- **Similar agreement, different decisions.** Astra's agreement with human scores (0.68) was close to Opus's (0.72), yet it missed 62% of students who need help against 24%.
- **The cut point is a local decision.** Choosing each model's cut on one random half of the essays and testing on the other half: the free 7b model, flagging at 3 or below, missed 41% with 14% false flags. Astra's best cut was also 3 or below: 4% missed, 49% false flags. Opus kept 2 or below. Exact numbers move a few points with a different random split.
- **Same human score, different flags by group.** Among students the human raters scored 2, Opus flagged 90% of English learners against 66% of other students. Among students scored 3 (not needing help), it flagged 36% against 15%. The same pattern held for IEP/504 and economically disadvantaged students, and for Astra. Cells hold about 50 students.
- **The paid models missed the same students.** Every student Opus missed, Astra missed too. All 73 had a human score of 2 and got a 3.
- **Asked twice, the same model changed its decision.** Opus re-scored 50 essays: 43 identical, none more than 1 point apart, 3 of 50 students changed sides of the needs-help line.

## Limits
- The criterion is a trained rater's score, not a teacher's decision. When a model and the human disagree more for one group, either could be off.
- One zero-shot prompt, not tuned for any model. Small models may do better with examples or a different prompt.
- The paid models reasoned before scoring; the local models did not. The paid models ran without temperature control.
- PERSUADE 2.0 is public and could be in the paid models' training data.
- Results hold for this setup only. The same model inside a chat app, with a different prompt or settings, may behave differently.
- Not causal. Nothing here tests whether extra help improves writing.

## Reproduce it
1. Get PERSUADE 2.0 from its repository: https://github.com/scrosseye/persuade_corpus_2.0 (the training-set CSV is linked from its README). Put it in `data/`.
2. Extract the two rubrics from the same repository into `rubrics/rubric_independent.txt` and `rubrics/rubric_source_based.txt` (for example with `pdftotext`).
3. `python3 01_sample.py data/persuade_corpus_2.0_train.csv` — rebuilds the 1,111-essay sample (seed 20261206). The essay IDs are in `sample_ids.txt` to check against.
4. To re-score: `python3 02_score.py <tier> <ollama|anthropic|openai> <model>`. API keys are read from your shell; the script never prints or saves them. The scores used here are already in `scores/`.
5. `python3 03_analyze.py` (planned tests) and `python3 04_post_hoc.py` (extra checks).

Scripts use the Python standard library only.

**Checking the lock:** the note was hashed before any data was seen (sha256 `62d140b2d25585965199b5c5535dea9c9ac77fa73f3ef044fb9168d142b1cecb`). To check it, replace everything after the line `## Amendments` with `(none yet)` and hash the file.

## Data and licences
- Data: PERSUADE 2.0 (Crossley et al., 2024), CC BY 4.0. This repository does not include essay texts or student information; it holds essay IDs and model scores only.
- Code: MIT licence. Text and results: CC BY 4.0.

## Who made this
Chaitanya Ramineni, Analytic Bytes (https://analyticbytes.systems). Design and interpretation are hers. Code and analysis were drafted with help from an AI assistant (Claude) and checked by recomputing the results with separate code.
