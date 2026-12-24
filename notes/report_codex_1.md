# Skylark report | Round 1

## Three weaknesses and fixes

1. **Two gains look contradictory.** The blends with history differ by 6.2 points (84.2% → 90.4%). Fine-tuning Nano alone gained 8.2 (80.6% → 88.8%). Label both baselines below. Replace the third card with “Watch the 23-second walkthrough”. The PDF lacks a link. Fill `text.json`’s empty `video` field with the private URL and test the export.
2. **The diagram obscures what happens without history.** “Skipped” covers both adjustment and selection. Split the box. “Without earlier labels, select the stage with the highest image score.”
3. **The candidate’s reasoning is hard to find.** Keep the two-photo table. Replace the alternative-network row with two lines explaining what an earlier photo might add beyond its label and why both metrics mattered. **Personal observations, feelings and decisions require Deepak’s own words.** The 22 inspected errors came from a separate four-run blend.

## Ranked visual changes on two A4 pages

1. **Compare models directly.** Replace page 1’s “What moved the score” plots with a full-width, 40 mm table using `steps[].acc` and `macro_f1`.

   | Model | Accuracy | Macro F1 |
   |---|---:|---:|
   | Frozen Nano + logistic regression | 80.6% | 0.771 |
   | Average two frozen models | 82.0% | 0.787 |
   | Add site history | 84.2% | 0.813 |
   | Fine-tuned Nano, image only | 88.8% | 0.862 |
   | Average 12 ConvNeXt runs | 89.8% | 0.873 |
   | **Add site history (weight 0.5)** | **90.4%** | **0.881** |

2. **Trace one prediction.** Replace the pipeline paragraph with arrows in the existing full-width, 50 mm diagram. Keep the feature maps. Label 96×768 “example input”. From GPU notes, show 64×512 and 96×768 runs → average each stage’s score across 12 runs → adjust using site, earlier stage and survey gap → highest score. Route 107 targets (680 − 573) directly to selection. Move folds to validation.
3. **Make the whole-table rule visible.** In the existing stage strip, replace the Purlin tile with the brief’s example. Show all purlins and outline one missing module. Caption “One gap keeps the table at Purlin.”
4. **Show how often labels change.** Replace the half-width transition matrix and repeated bullets with a 30 mm bar. Sum `moves` below/on/above the diagonal. Of 1,550 repeat visits, 24 show a lower stage, 750 the same and 776 a higher one.
5. **Keep the error diagrams.** Keep supplied photos out of the ZIP even for private delivery. In the current half-width, 50 mm panel remove the tan diagonals that make Rafter resemble Bracing. Keep `cm` arrows 49/200 and 27/246. Use three real strips of high-confidence development errors here only with Skylark’s explicit permission. Each needs a verified label, prediction, confidence and model version. Aggregates cannot supply these.
6. **Quantify overstatement.** Replace the unsupported pixel-width claim with one line below the arrows. Sum `cm` above the diagonal. “Of 230 errors, 148 overstated progress and 82 understated it.”

## Exact wording for remaining claims

- **Split** — “Targets cover new regions at the same four sites. Holding out whole regions keeps repeat views of each table together.”
- **Skipped stages** — “In 53 cases the next survey after Piling showed Module Completed. Work between surveys is unobserved.”
- **Thin steel** — “Fine-tuning Nano raised accuracy by 8.2 percentage points on the same folds.”
- **Site history** — Mark lab rows 6–7 as a separate frozen-model check. “With weights chosen on other folds, site history beat pooled history in all five folds (83.3% → 84.0% overall).”
- **Two photos** — Keep the pre-agreed rule. “The equal mix corrected 23 predictions and introduced 25 errors. Neither metric improved.”
- **Review** — “The 479 lowest-confidence predictions contained 166 errors. Accuracy on the other 1,916 was 96.7%.”
- **Next test** — “Compare whole-image predictions with the lowest stage across sections. Track overestimates and macro F1 on the same folds.”

## Reading order

**Page 1** — Task, scores and video → whole-table rule → data and regional split → vision and history → results → site risk.

**Page 2** — Two-photo test and rationale → smaller experiments → failures → review workload → next test → limits and AI note.
