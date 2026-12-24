# Skylark submission review

**Keep the existing CSV and correct the report before submission.** I found no rule violation in the stated prediction path and no compelling reason to change the blend. **.900 accuracy / .875 macro F1** describes fold-selected history weights. The fixed 0.5 score could coincide, but the run records cannot establish that. The required fixes concern reporting only.

I checked the brief, notes, all 13 source files and all 13 run JSONs. This is a code and records audit. The invocation, validator pass and VM deletion are taken from the task. No confidential inputs, predictions or weights were inspected.

## What the evidence supports

**Training and scores** (`lab_notes.md` lines 49–70). All 13 individual configurations and **26 of 26 image-only metrics** match the JSONs to the displayed precision. Each lists folds 0–4 and prediction enabled. Twelve runs used 12 epochs. `nano_none_long` used 30. Seeds are base values plus fold index. AdamW, flips, scale and shift, brightness and contrast, smoothing 0.1 and final-epoch inference match `train.py:20–36,42–68`. Also mention pretrained weights, inverse-square-root class weighting and horizontal-flip averaging at inference. The JSONs do not record the GPU or VM lifecycle.

`train.py:65–68` logs pooled out-of-fold (OOF) image scores. **The 16 history pairs and three image-only blend pairs are absent from the JSONs.** `compare.py:8–12` can produce them from saved development probabilities. Averaging reported metrics cannot reproduce a probability blend. Treat these numbers as reported by the author. Specify the four exact tags if retaining the four-run comparison. Size alone leaves multiple possible selections.

| Claim in lines 72–76 | Defensible reading |
|---|---|
| Seed variation and “within noise” | Nano 64×512 image accuracy changed by 1.17 percentage points for RGB and 1.00 for dimming. Thread counts also changed from 6 to 4. Small RGB changed by only 0.13 and 0.17 points at the two sizes. Two seeds do not estimate uncertainty in a paired blend comparison. Say the gaps are small and their reliability is unknown. |
| Dimming did not help | At matched size, architecture, epochs and seed, scaling outside-mask RGB to 35% lowered image accuracy by 0.13–0.46 points and macro F1 by 0.21–0.57 points in all four pairs. With history, the notes show two wins and two losses, including Nano 64 seed 100 rising from .855 to .864 F1. This tests one dimming rule. It cannot establish the value of masks generally or the contribution of dimmed members to the ensemble. |
| Larger inputs helped Small | For RGB Small, 96×768 versus 64×512 gained 0.54 and 0.58 accuracy points, and 0.62 and 0.78 F1 points, across two matched seeds. Nano has only seed 0 at both sizes. It lost 0.50 accuracy points in RGB and 0.17 dimmed. Limit the conclusion to these comparisons. |
| Choice fixed in advance | The task confirms the final recipe. `gpu_train.sh` covers rounds 1–2 only. The files cannot date the decision relative to round 4 or the first blend score. `predict.py` defaults to 0.5 today, and the earlier notes call row 4 tuned. Avoid claiming a fully prespecified experiment. |

**Error analysis** (lines 78–83). The four-run result is distinct from the submitted blend. 233 errors in 2,395 rows imply .9027 accuracy, consistent with .903. The 79% adjacent errors, confusion counts 47/30/23 and 156 at s_dc43 require the original output. 156/233 is a share of errors. A site error rate needs the site's development row count. `error_sheet.py:7–15` takes the 22 highest-confidence development mistakes after site-specific fusion with fold-selected weights. `errors.py:7–10` uses pooled history at 0.5 instead.

Visible purlins may cover only part of the target or belong to a neighbour. Bracing can still be correct under the whole-table rule. Partial holes or missing modules likewise illustrate possible overprediction. A selected set of confident mistakes cannot establish label errors, prevalence or what drove the model. Attribute sightings and “no labels changed” to the reviewer. No relabelling step appears in the code.

**Earlier review** (lines 43–47). ID checks, fold saves and the AMP schedule guard exist. The auxiliary per-fold `targets` array has no separate target IDs, but the final `eval_*` files do. The affine bounds imply up to 6.5% horizontal and 6% vertical edge loss in continuous coordinates. The ±0.04 vertical shift is ±2% of image height. The reported 11% and 6.2% margins are unverified here. Avoid guaranteeing visibility.

## Final choice and leakage

**Retain equal run weights.** Seven Nano and five Small runs give the families 7/12 and 5/12 of the image probability average. EfficientNet is excluded. The reported Small-only and four-run gains over the full blend are respectively .002/.003 and .003/.005 in accuracy/F1 with fold-selected history. The four-run image-only pair is lower. Selecting a subset after many comparisons on the same folds adds selection risk. These data establish neither a reliable improvement nor equivalence.

**Keep 0.5.** The notes report .484 accuracy for simply copying a previous stage, yet adding history to the frozen blend improved both development metrics. That supports using history cautiously. The exponent halves its contribution on a log scale, a reasonable compromise with sparse transitions and imperfect image calibration. The full blend's reported .002/.002 gain with fold-selected history offers limited evidence about the optimal fixed exponent.

**Validation caveat.** `history.py:31–45` chooses among 0, .25, .5, .75 and 1 by macro F1 on the other four folds. To choose fold A's weight, it scores predictions on folds B–E whose image models and transition estimates were trained with A. This indirect dependence prevents a fully nested estimate, including for rows 6–7. It does not introduce evaluation labels. Even fixed-weight OOF uses one held-out model per run per row, whereas deployment averages five.

**Prediction path.** `common.py:13–21` groups development by region. `train.py:42–67` fits on training folds and runs targets in evaluation mode after fitting. `predict.py:25–31` aligns IDs, averages the 12 sets of five-fold probabilities, then applies history once. For each class, `history.py:11–29` multiplies the mean by `sqrt(P(class | site, previous stage, gap bin) / P(class))` and renormalizes before argmax. Counts and priors come only from development. Site rows shrink toward pooled gap rows with 20 pseudo-counts. Only a supplied labelled predecessor is used. Resolved links must match table and precede the target survey. Missing labels leave image probabilities unchanged. Target IDs and the one-to-one output merge are checked.

Two limits matter. Development transition code looks up previous labels in the full development map, so linked observations must stay in the same fold. Region grouping guarantees this only if tables stay in one region. Also, `eda.py` summarizes evaluation metadata and supplied history. No such aggregates feed the predictor. Keep these descriptive and document that all model choices used development results alone. The validator pass cannot verify either condition.

## CPU priorities for the submission (45 minutes total)

1. **Verify the exact history setting, 10 min.** If the original private workspace already has development OOF caches, run the command below there with the original fold assignment. Record `image only`, `site=True w=0.5` and the selected fold weights separately. If unavailable, omit the fixed-weight score and identify .900/.875 only as the reported fold-selected result.
2. **Edit the 1–2 page report, 18 min.** Use the author's own reasoning, a matched experiment, one failure, a next step and an accurate AI-use disclosure. Separate the four-run examples from the final model. Remove unsupported certainty about noise, labels and timing.
3. **Check development links and document reproduction, 10 min.** In the original environment verify each linked development pair shares table, region and fold with strictly increasing survey index. Record all 12 tags, JSON settings, fold environment and the final `predict.py --runs` invocation with `--w 0.5`. The shell launcher alone covers six runs.
4. **Check the ZIP, 7 min.** Include the validated CSV, code, reproduction instructions and report. Exclude supplied data, contact sheets, caches, weights and private logs.

```text
python src/history.py nano_dim nano_dim_hi nano_dim_s1 nano_none nano_none_hi nano_none_long nano_none_s1 small_dim_hi small_none small_none_hi small_none_hi_s1 small_none_s1
```

**Skip** further subset searches, retuning weights, CPU retraining and manual prediction edits. The last is forbidden. Preserve the 16:40 IST target.

## Six interview questions

1. **What does region holdout actually test?** Repeated tables and neighbouring crops stay together if links respect regions. Shared sites leave unseen-site transfer untested.
2. **Is history tuning genuinely nested?** Fold A trained the models scored on B–E. Strict nesting refits inside A's training split. Fixed 0.5 avoids this tuning step.
3. **Why divide by a prior and use 0.5?** The ratio adjusts image scores for history, site shrinkage stabilizes sparse counts, and imperfect calibration motivates tempering. Missing history gives image-only scores.
4. **Why retain twelve runs when four scored higher?** Cover the 7/5 mix, selection across reused folds and how paired resampling of whole regions would quantify uncertainty.
5. **What did the ablations isolate?** Cite matched deltas, the mixed fused results for 35% dimming and the missing second high-resolution Nano seed.
6. **How would you distinguish partial work from a bad label?** Apply the whole-table rule, separate neighbouring structures, explain confidence selection bias and propose independent development review.

SUBMIT AFTER FIXES
