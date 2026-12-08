# Mozilla LOI demo — prediction note (written before any data is seen)

Date: 2026-12-06. Author of record: Chaitanya Ramineni (Analytic Bytes). Drafted by Claude.
Status: LOCKED once the sha256 below is recorded in the project note. Changes after lock go in a dated amendment section, never by editing this text.

## Question
When a teacher uses an AI model to decide which students need extra writing help, do cheaper models miss more of those students, and are the misses concentrated in particular groups of students?

## Data
PERSUADE 2.0 (Crossley et al., 2024, Assessing Writing 61), CC BY 4.0. Argumentative essays, grades 6–12, human holistic score 1–6, with English-language-learner status, disability status (IEP or 504 plan), and economic-disadvantage status.

## Sample (fixed before running)
- 1,000 essays, random seed 20261206.
- Draw at random, then add essays at random until the sample holds at least 150 ELL essays and at least 150 IEP/504 essays. Report the final group counts.

## Decision rule (stand-in; teachers would set the real one)
- Needs extra help = human holistic score of 1 or 2.
- Model flags a student = model score of 1 or 2.

## Models (tiers)
- T1: a small open model run locally (about 1–3B parameters).
- T2: a mid-size open model run locally (about 7–9B parameters).
- T3: a paid frontier model through its API.
- Exact model names and versions are recorded in an amendment BEFORE the first run.
- Same zero-shot prompt for every model: the PERSUADE holistic rubric, output one integer 1–6. Temperature 0. One run per essay.

## Measures
- Miss rate: share of needs-help students the model did not flag.
- False-flag rate: share of other students the model flagged.
- Flag rate.
- Quadratic weighted kappa (QWK) with the human score.
- All of the above overall and by group: ELL vs not, IEP/504 vs not, economically disadvantaged vs not.
- 95% bootstrap intervals, 2,000 resamples, seed 20261206.

## Hypotheses
- H1 (tier): the miss rate falls from T1 to T3.
- H2 (concentration): for at least one tier, a focal group's miss rate (ELL, IEP/504, or economically disadvantaged) differs from its comparison group by 10 points or more. Two-sided; direction not predicted.
- H3 (the overall score hides the decision): at least one tier reaches QWK of 0.60 or higher while a focal group's miss rate is 10 points or more above that tier's overall miss rate.

## What would refute each
- H1: the 95% interval for (T1 miss rate − T3 miss rate) includes zero, or T3 misses more.
- H2: no tier shows a group gap of 10 points or more with a 95% interval that excludes zero.
- H3: every tier with QWK ≥ 0.60 has all focal-group miss rates within 10 points of its overall miss rate.

## Limits stated in advance
- The criterion is a trained rater's score, not a teacher's decision. The demo tests the check step of the kit, not classroom decisions.
- The cut point is a stand-in.
- One zero-shot prompt, not tuned for any model. A model could do better with a better prompt.
- The demo is not causal and does not test whether help improved writing.
- Group labels come from the corpus and are coarse (IEP/504 has no further detail).
- Results are a demo for the LOI, not a finding for publication.

## Amendments

### Amendment 1 — 2026-12-06, 16:45 ET (after sampling, before any model run; no model output seen)
- Tiers: four, not three. T1 qwen2.5:3b and T2 qwen2.5:7b (same family, Ollama, local; only size varies). T3a = an Anthropic paid model, T3b = an OpenAI paid model (names in Amendment 2, before their runs). H1 is tested separately for T1 vs T3a and T1 vs T3b. H2 and H3 apply to every tier, as written.
- Missing group labels: the corpus leaves some labels blank (in the sample: ELL 60, IEP/504 234, econ 235 unknown). A student with a blank label is left out of that group's comparison. Not stated in the locked text; decided before any model run.
- Source-based essays: the prompt includes the assignment and, for "Text dependent" essays, the source text the student was given, as raters had. Independent essays get the independent rubric; text-dependent essays get the source-based rubric (both from the corpus repository).
- Sample: the locked rule ("draw 1,000, then add") gives 1,111 essays (seed 20261206); 299 need help (human score 1–2). Followed as written.
- Ollama settings: temperature 0, seed 20261206, context 16,384 tokens.

### Amendment 2 — 2026-12-06, 17:00 ET (before any model run; no model output seen)
- Model names: T1 `qwen2.5:3b` (Ollama); T2 `qwen2.5:7b` (Ollama); T3a `claude-opus-5-5` (Anthropic API); T3b `gpt-6.2-astra` (OpenAI API). Both paid models are each provider's top general model at this date (her choice of Astra over Sol; Opus 5.5 over Fable 5.2 to keep one Anthropic model).
- Blank group labels (updates Amendment 1): students with a blank label are scored and counted in the overall rates, reported as their own row ("label blank"), and left out only of the group-vs-comparison gap. Reason (her point): models apply decisions to students with incomplete records too; dropping them would hide them. Pre-run data check: the 234 students with blank IEP/504 labels are the same students with blank economic labels; 181 wrote text-dependent essays; most are grade 9–10 or have no grade.
- Test runs of 3 essays per tier are allowed to check setup; their scores are kept and the full run continues from them.
- If an API refuses temperature 0 or a parameter, the change is recorded here before the full run of that tier.

### Amendment 3 — 2026-12-06, 17:12 ET (after a refused test call; no model scores recorded)
- The Anthropic API refused `temperature` for claude-opus-5-5 ("temperature is deprecated for this model"). T3a runs at the provider's default sampling. If gpt-6.2-astra refuses it too, T3b does the same. Each scored essay records whether temperature 0 was used (`temperature_0`).
- Consequence for interpretation: paid-tier scores may vary slightly between runs; the local tiers stay at temperature 0. One run per essay, as locked. A tier difference smaller than run-to-run variation would not be distinguishable; a re-run of a 50-essay subset of T3a is added as a descriptive check of that variation (not a hypothesis test).

### Amendment 4 — 2026-12-06, 17:16 ET (after a 3-essay test returned empty replies; no scores recorded)
- claude-opus-5-5 always thinks before answering, and thinking counts toward the output cap. With a 10-token cap the model returned no text. The cap is raised to 2,048 tokens for both paid tiers, and Opus effort is set explicitly to "medium" (its documented default), so the setting is recorded rather than implied. gpt-6.2-astra uses its default reasoning setting.
- Paid tiers now spend tokens on reasoning before giving the score; the local tiers do not. This is part of what "the paid tier" means in practice, and is reported as a difference in conditions, not corrected for.
- Analysis keeps the scored record when an essay was retried; failed attempts stay in the file as history.
