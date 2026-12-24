# Skylark review before the H100 run

I found no fitting leakage or image–label mismatch in the intended five-fold run. **The unresolved issue for the rental is whether the supplied archives may be staged there.** The other findings concern preserving paid work, checking identities and interpreting the scores.

I read `PROBLEM.md`, `notes/lab_notes.md`, all nine Python files and `src/gpu_run.sh`. This was a static review. I used the counts in the notes for arithmetic checks. I did not access data, reproduce scores or run the pipeline.

## Findings

### BLOCKER — Staging the data on the rental

`PROBLEM.md:22`, `src/gpu_run.sh:2–7`. The rule says “no public notebooks, repositories or uploads.” The script assumes both supplied archives are already on the rented host and extracts them there. It performs no upload itself. The wording leaves it unclear whether a private transfer to this third-party machine is allowed. Paying before resolving that could leave the hour unusable.

**Smallest fix.** Check whether the data owner's terms cover this private rental before booking or transferring anything. If they already do, this blocker is cleared and I would start the full run. Otherwise use a machine where the data may already be processed.

### SHOULD FIX — The final ID join cannot verify which image produced a prediction

`src/common.py:28–36`, `src/train.py:39–41,59–63`, `src/history.py:24–25`, `src/predict.py:11,25–30`. Pixel caches are reused by name and size. Prediction arrays carry no IDs. If two machines read the same targets in different orders, probabilities attach to the wrong IDs *before* the merge. Even a perfect one-to-one join then passes. Separately, `validate='1:1'` checks uniqueness but a left join can still write an empty stage for an unmatched target. An unmapped stage is also treated as a target.

**Smallest fix.** Save and check ordered observation IDs with each cache and prediction array, plus fold IDs for development. Rebuild mismatched pixel caches. Check the inferred target IDs against `targets.csv`, join explicitly on `observation_id` in manifest order and require exactly one valid stage per target before writing only `observation_id,stage`.

### SHOULD FIX — The script stops at setup and a late interruption loses completed folds

`src/gpu_run.sh:4–18`, `src/bench.py:1–10`, `src/train.py:42–48,52–64`. The script installs packages, checks CUDA, builds both sizes of cache and exits at `SETUP_OK`. Running it alone starts zero folds. The first pretrained model load is still ahead. The benchmark measures CPU training at one size. With 2,395 rows, four setups, five folds and 12 epochs, about 14,200 batches must fit in the hour, roughly 0.25 seconds each **before** setup and inference. The first four folds of a setup have no saved predictions if the fifth is interrupted.

**Smallest fix.** Have a launcher ready for all four combinations of `none`/`dim` and `64×512`/`96×768`, with distinct tags and `--predict` each time. Check that pretrained weights load before decoding both image sizes. Time the first epochs including the larger size. Save each finished fold's validation IDs, probabilities and target probabilities separately. Combine only after checking fold coverage.

### SHOULD FIX — Partial runs can silently change the comparison

`src/train.py:39,61–64`, `src/history.py:25–35`, `src/errors.py:7–11`, `notes/lab_notes.md:3,25`. Each invocation starts with fresh NaNs and overwrites files for that tag. Running folds 2–4 under a pilot tag loses folds 0–1. Averaging with a partial run silently restricts scoring to the intersection of completed folds. The copy-previous comparator still uses *all* history rows. This matters for the two-fold pilot. It does not establish a problem with the reported full baseline.

**Smallest fix.** Use distinct pilot tags. Print the scored folds and row count, require complete finite arrays for final results and use `ok & has` for both sides of the copy-previous comparison.

### MINOR — A previous ID is trusted without checking table or time

`src/history.py:13,19,24,31–32`, `src/predict.py:26–27`. Training transition rows are restricted by fold, but the previous-label map spans all development rows. The evaluation map spans all supplied labelled histories. A mislinked ID could import a held-out label into a training count or another table's label into a prediction. I found no evidence of a bad link. **Smallest fix.** Assert once that resolved links stay on the same table, point to an earlier survey and, for development, stay in the same fold. Keep the image-only fallback for absent history.

### MINOR — The scheduler can advance without an optimizer update

`src/train.py:47–49,54–56`. If AMP detects nonfinite gradients, the scaler can skip the optimizer step. The unconditional scheduler step still consumes part of warmup or decay. **Smallest fix.** Compare the scale before and after the update and advance the scheduler only when the scale did not drop.

### MINOR — Augmentation can hide decisive edge evidence

`PROBLEM.md:8–9`, `src/train.py:26–28`. A horizontal sampling scale of 0.92 with a shift of 0.05 can exclude about 6.5% from one edge. A missing end module could disappear while the example retains its original label. How often this affects the table is unknown. **Smallest fix.** Keep flips and photometric changes, and reject transforms that crop the target mask, or disable zoom-in and translation for the first run.

### MINOR — The fusion score and the tuning caveat need more precise wording

`src/history.py:1–3,18–21,27–33`, `src/baseline.py:18`, `src/train.py:45,55`, `src/errors.py:10`, `src/predict.py:10`, `notes/lab_notes.md:21–24,33`. The Bayes interpretation at weight 1 assumes calibrated probabilities under a common prior and conditional independence of image and history given stage. Class weighting changes the effective prior and label smoothing changes the training targets. A score over 0.8 can flag cases for inspection but cannot establish a label error. The script prints image-only and weights 0.25, 0.5, 0.75 and 1. It selects none automatically. Error analysis fixes 0.5 and prediction defaults to 0.5. Reusing folds for weight choice leaves the size of any optimism unknown.

**Smallest fix.** Call this a weighted fusion score. Describe row 4 as a development result tuned on the same folds and drop “slightly.” Record the chosen weight with the runs and use that value for both analysis and prediction. Use outer held-out folds if an independent estimate is needed.

### MINOR — Stage counts cannot explain a reversal

`src/eda.py:18–20`, `notes/lab_notes.md:10–11`. The transition table counts differences between observed labels. It cannot identify rework or label noise, or tell what happened between visits. **Smallest fix.** Describe these as possible explanations and say intermediate stages were unobserved.

## Checks that passed

- **Split and fitting.** `src/common.py:13–26,39–40`, `src/baseline.py:8–20`, `src/train.py:41–46`. Development folds group whole regions. Frozen feature extraction uses evaluation mode. The scaler, logistic regression, CNN and class weights fit on training rows only. Macro F1 includes all eight classes. `src/eda.py:5–21` inspects evaluation metadata and supplied history. Region overlap informed the split rationale in `notes/lab_notes.md:7`. I found no path from those statistics or target predictions into fitted parameters or a model ranking.
- **Ordering, masks and inference.** `src/common.py:32–35`, `src/train.py:20–37,43–64`. Shuffled batch indices are sorted before indexing both images and labels. The second sort is redundant. Validation and target indices are already ascending. Nearest-neighbor masks preserve the foreground test. Dimming retains 35% outside and 100% inside before the shared transform. Both modes feed three normalized RGB channels. Inference disables random augmentation and averages original and horizontally flipped probabilities.
- **Training and outputs.** `src/train.py:47–64`. The schedule counts the full batches actually attempted. AMP scaling and backward order are correct apart from the skipped-step case. Each fold uses its final epoch. Validation predictions return to their original rows. With `--predict`, each tag saves the mean target probabilities over requested folds, out-of-fold probabilities and run metadata. It saves no model weights.
- **History and scope.** `src/history.py:9–21,30–32`, `src/predict.py:23–30`. Both transition counts and the empirical class prior use training folds only, then all development rows for final inference. The pooled row receives one uniform pseudocount in total. Each gap row gets ten counts distributed like the pooled row. The bins are literally `1-7 days` and everything else. Fusion multiplies by the powered transition-to-prior ratio and renormalizes. Missing history leaves the image distribution unchanged.
- **Earlier labels and CSV.** `src/history.py:13,19,24`, `src/predict.py:25–30`. Only the referenced previous ID supplies a label. Evaluation lookup contains labelled rows only. The requested runs' probabilities are averaged before fusion. With matching IDs and an ID-only manifest the output preserves manifest order, uses the eight stage names and omits the index.
- **Reported arithmetic.** `notes/lab_notes.md:6–8,17,21–22,27–30`. Predicting the largest class gives 500/2,395 = 0.209 accuracy and 0.043 macro F1. The 392 errors imply 0.836 accuracy. The eight listed F1 values average to 0.806. Copy-previous is correctly labelled as a history-only result.

NO-GO
