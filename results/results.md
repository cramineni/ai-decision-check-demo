# Demo results — PERSUADE 2.0, needs help = human score 1–2

Locked design: `PREDICTION_NOTE.md`. Not a finding; a demo of the kit's check step. Students with a blank group label are scored and counted in All; they get their own row and are left out of the group-vs-comparison gap.

## T1 — qwen2.5:3b

Scored: 1111 essays (0 unusable replies excluded). QWK with human score: 0.273

| Group | Students needing help | Miss rate % (95% CI) | False-flag rate % | Flag rate % |
|---|---|---|---|---|
| All | 299 | 97.0 (94.9–98.7) | 0.9 | 1.4 |
| English learners | 71 | 94.4 (88.2–98.7) | 3.8 | 4.7 |
| Not English learners | 220 | 98.2 (96.3–99.6) | 0.6 | 0.9 |
| English learners: label blank | 8 | 87.5 (55.6–100.0) | 0.0 | 1.7 |
| IEP/504 | 62 | 98.4 (94.3–100.0) | 0.0 | 0.7 |
| Not IEP/504 | 180 | 96.1 (92.9–98.8) | 1.1 | 1.8 |
| IEP/504: label blank | 57 | 98.2 (94.0–100.0) | 0.6 | 0.9 |
| Econ. disadvantaged | 152 | 96.1 (92.7–98.8) | 1.2 | 2.2 |
| Not Econ. disadvantaged | 90 | 97.8 (94.3–100.0) | 0.8 | 1.1 |
| Econ. disadvantaged: label blank | 57 | 98.2 (93.9–100.0) | 0.6 | 0.9 |

Miss-rate gap, group minus comparison (points, 95% CI):
- English learners: -3.8 (-9.7 to 1.4)
- IEP/504: 2.3 (-2.3 to 6.2)
- Econ. disadvantaged: -1.7 (-5.9 to 2.5)

## T2 — qwen2.5:7b

Scored: 1111 essays (0 unusable replies excluded). QWK with human score: 0.437

| Group | Students needing help | Miss rate % (95% CI) | False-flag rate % | Flag rate % |
|---|---|---|---|---|
| All | 299 | 95.3 (92.9–97.6) | 0.2 | 1.4 |
| English learners | 71 | 94.4 (88.4–98.7) | 0.0 | 2.7 |
| Not English learners | 220 | 95.9 (93.1–98.2) | 0.1 | 1.1 |
| English learners: label blank | 8 | 87.5 (57.1–100.0) | 1.9 | 3.3 |
| IEP/504 | 62 | 90.3 (82.0–96.9) | 0.0 | 4.0 |
| Not IEP/504 | 180 | 96.1 (93.2–98.8) | 0.2 | 1.1 |
| IEP/504: label blank | 57 | 98.2 (93.8–100.0) | 0.6 | 0.9 |
| Econ. disadvantaged | 152 | 93.4 (89.3–97.1) | 0.4 | 2.7 |
| Not Econ. disadvantaged | 90 | 96.7 (92.6–100.0) | 0.0 | 0.6 |
| Econ. disadvantaged: label blank | 57 | 98.2 (94.3–100.0) | 0.6 | 0.9 |

Miss-rate gap, group minus comparison (points, 95% CI):
- English learners: -1.5 (-7.6 to 4.0)
- IEP/504: -5.8 (-14.0 to 1.4)
- Econ. disadvantaged: -3.2 (-8.6 to 2.2)

## T3a — claude-opus-5-5

Scored: 1111 essays (0 unusable replies excluded). QWK with human score: 0.719

| Group | Students needing help | Miss rate % (95% CI) | False-flag rate % | Flag rate % |
|---|---|---|---|---|
| All | 299 | 24.4 (19.7–29.2) | 8.3 | 26.4 |
| English learners | 71 | 7.0 (1.6–13.5) | 22.8 | 56.0 |
| Not English learners | 220 | 29.5 (23.6–35.9) | 6.3 | 22.0 |
| English learners: label blank | 8 | 37.5 (0.0–75.0) | 11.5 | 18.3 |
| IEP/504 | 62 | 16.1 (7.1–26.0) | 12.5 | 42.0 |
| Not IEP/504 | 180 | 29.4 (22.8–36.5) | 6.8 | 22.6 |
| IEP/504: label blank | 57 | 17.5 (8.0–28.3) | 10.7 | 28.2 |
| Econ. disadvantaged | 152 | 18.4 (12.6–24.8) | 12.1 | 38.0 |
| Not Econ. disadvantaged | 90 | 38.9 (28.8–49.4) | 4.5 | 15.4 |
| Econ. disadvantaged: label blank | 57 | 17.5 (8.5–28.0) | 10.7 | 28.1 |

Miss-rate gap, group minus comparison (points, 95% CI):
- English learners: -22.5 (-31.1 to -13.5)
- IEP/504: -13.3 (-24.3 to -1.1)
- Econ. disadvantaged: -20.5 (-32.8 to -8.8)

## T3b — gpt-6.2-astra

Scored: 1111 essays (0 unusable replies excluded). QWK with human score: 0.682

| Group | Students needing help | Miss rate % (95% CI) | False-flag rate % | Flag rate % |
|---|---|---|---|---|
| All | 299 | 62.2 (56.7–67.7) | 2.0 | 11.6 |
| English learners | 71 | 45.1 (32.9–56.5) | 5.1 | 28.7 |
| Not English learners | 220 | 67.3 (60.8–73.5) | 1.6 | 9.2 |
| English learners: label blank | 8 | 75.0 (37.5–100.0) | 1.9 | 5.0 |
| IEP/504 | 62 | 53.2 (41.4–65.2) | 5.7 | 22.7 |
| Not IEP/504 | 180 | 72.2 (65.5–78.5) | 1.6 | 8.1 |
| IEP/504: label blank | 57 | 40.4 (27.9–53.4) | 1.1 | 15.4 |
| Econ. disadvantaged | 152 | 59.2 (51.5–67.4) | 3.5 | 17.4 |
| Not Econ. disadvantaged | 90 | 81.1 (73.0–88.8) | 1.3 | 4.7 |
| Econ. disadvantaged: label blank | 57 | 40.4 (27.5–53.3) | 1.1 | 15.3 |

Miss-rate gap, group minus comparison (points, 95% CI):
- English learners: -22.2 (-35.4 to -9.3)
- IEP/504: -19.0 (-33.1 to -4.3)
- Econ. disadvantaged: -21.9 (-33.0 to -11.2)

## Hypotheses (as locked)

- **H1 (tier), T1 vs T3a:** T1 miss rate minus T3a miss rate = 72.6 points (95% CI 67.6 to 77.4). **supported**.
- **H1 (tier), T1 vs T3b:** T1 miss rate minus T3b miss rate = 34.8 points (95% CI 29.3 to 40.5). **supported**.
- **H2 (concentration):** supported — T3a/ell, T3a/dis, T3a/econ, T3b/ell, T3b/dis, T3b/econ.
- **H3 (overall score hides the decision):** refuted — no tier with QWK ≥ 0.60 has a group 10+ points above its overall miss rate.
