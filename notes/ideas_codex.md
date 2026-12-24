# Skylark | Six tests for the last GPU hour

**Run 1 and 2 on saved predictions. Give the next available GPU time to 3.** The lab notes count 48 Rafter → Bracing errors and 37 in reverse, together 22% of all errors. Both directions are costly, so a simple bias toward one class could hurt the other.

Ranked by likely **additional macro F1 per minute**. Times are estimates for local implementation and then five-fold execution with warm caches. No H100 timings were supplied.

| Rank | Change | Code | Extra run | Reason for rank |
|---|---|---:|---:|---|
| 1 | Blend RGB and dimmed views | <1 min | <10 s | Uses planned outputs directly |
| 2 | Shrink site transitions toward the pooled history model | 2–4 min | <10 s | Tests site differences without retraining |
| 3 | Resolve Rafter vs Bracing using finer spatial features | 6–10 min | 0.5–2 min | Largest measured confusion |
| 4 | Estimate change from paired images | 4–7 min | <30 s after 3 | Broad coverage, weaker evidence of added signal |
| 5 | Keep the entire table visible during training | 1–2 min | ~2–5 min + validation | Cheap code, costs a full refit |
| 6 | Weight the ordinal boundary at Bracing | 2–4 min | ~2–5 min + validation | May improve order without fixing adjacent swaps |

## Common comparison

Use `common.load_dev()` unchanged (five whole-region folds, split seed 42). The control is the best planned single `convnext_nano.in12k_ft_in1k` run at its chosen size and mask setting. Let `p` be its image probabilities including the horizontal flip average, and `q` the result of `history.fuse` at fixed weight 0.5. Test each change alone. Keep training seed `0 + fold`, 12 epochs, last checkpoint, inverse-square-root class weights and cross-entropy with 0.1 smoothing unless explicitly changed below.

Fit all counts, scalers and classifiers on training regions only. For held-out history, follow `previous_observation_id` only to an earlier supplied record of that table. Compare **pooled out-of-fold (OOF) eight-class macro F1** and accuracy on identical rows. Show paired fold deltas, both swap counts and `s_dc43` accuracy with support. Use folds 0–1 only to screen. Prefer gains in at least three folds, with accuracy breaking close calls. Recheck the combined winners once. Like the 0.836 accuracy / 0.806 macro F1 reference, these are development selection scores.

### 1. Average complementary views before applying history

At 64×512, use `p = (p_rgb + p_dim) / 2` from the two planned Nano runs, then fuse history once. Run `python src/history.py <rgb_tag> <dim_tag>` and read the 0.5 row. Compare with each matched single and the overall control. Neighbours can mislead RGB, while the 35% background in the dimmed view can suppress real cues near imperfect mask edges. Check whether the blend wins on rows where the two disagree. Highly correlated errors or one much weaker member can erase the benefit. Skip if a matched pair would require another run.

### 2. Let sites differ in how quickly work advances

In `history.table`, retain the existing gap bins and pooled transition row `T[g,j,:]` for gap `g` and previous stage `j`. Count transitions `N[s,g,j,:]` by full site ID on training regions. Replace that row in fusion with

```text
T_site = (N[s,g,j,:] + 20 * T[g,j,:]) / (sum(N[s,g,j,:]) + 20)
q      = normalize(p * sqrt(T_site / training_class_prior))
```

Zero support recovers pooled fusion. Missing history keeps `p`. Compare repeat visits overall and at `s_dc43` (0.761 accuracy across all visits, source of 374 targets). Test whether schedules vary by site. Allow jumps and reversals given 53 Piling → Module Completed transitions and 1.5% backwards visits. Sparse counts or site cues already visible in the image could make this worse. Fix shrinkage at 20 for every site, with no target-derived weights.

### 3. Train a two-class specialist on masked strips

Use frozen `resnet18.a1_in1k` in eval mode with `features_only=True, out_indices=(2,3)` on ImageNet-normalized 96×768 RGB. Cache the stride-8 and stride-16 maps' pooled features. At each level, area-resize the mask, divide the table bounding box into eight equal intervals along its width and take the mask-weighted channel mean in each nonempty interval. Concatenate the mean and standard deviation across intervals at both levels. Keep the base prediction for an empty mask.

Fit `StandardScaler` and balanced L2 logistic regression (`C=0.01`, 1,000 iterations) on **true Rafter or Bracing training rows only**. Let `r` be its Bracing probability. Where the image model's top two classes are this pair, keep their mass `m = p_R + p_B`, set `p_B = 0.5*p_B + 0.5*m*r`, then `p_R = m - p_B`. Apply normal history. Score all rows, checking both F1s and errors entering the pair from other stages.

The finer map has 12 rows at this size versus three at stride 32. Strip variation may reveal incomplete thin bracing that global pooling hides. Only 446 examples span the pair before splitting, and shadows can mimic braces.

### 4. Use the previous image to adjust the odds of staying put

Reuse 3's frozen features, independent of its classifier. On labelled training pairs fit two unweighted L2 logistic regressions (`C=1`) for `current == previous`. Model A uses one-hot previous stage, site and gap bin. B adds two standardized cosine distances between current and previous mean vectors, one per feature level. For a valid pair with previous stage `j`, modify only the existing fused score

```text
q[j] *= exp(0.5 * clip(logit(B) - logit(A), -2, 2))
q     = normalize(q)
```

Use each model's decision function for the logit. Missing history inputs or invalid masks leave the control unchanged. Compare with ordinary fusion on all rows and separately on unchanged versus advanced visits. About 48% of repeats stay put, and 573 of 680 targets have a previous label. The logit difference discounts what metadata already explains. Lighting or registration changes can mimic progress, and the current image already contributes to `q`.

### 5. Remove affine cropping and resampling

In `train.batch`, replace the training affine grid and reflection sampling with independent exact horizontal and vertical flips at probability 0.5 each. Keep brightness, contrast and mask treatment fixed. The existing zoom and translations can hide an unfinished end or blur a thin member. The label requires completion across the **entire** table. Compare with the identical Nano recipe, tracking overpredictions and the subset with a mask touching the outer 5% of the frame. Losing scale jitter could hurt transfer to unseen regions.

### 6. Add a soft ordinal loss at the weakest boundary

For zero-based stages, set `u[k] = sum(softmax(logits)[k:])` for thresholds 1–7. Add `0.3 * sum(w[k] * BCE(u[k], y >= k)) / 10` to the existing loss, using weights `[1,1,1,1,4,1,1]` in threshold order. Compute in float32 with clamped probabilities. Threshold 5 separates Rafter from Bracing. Keep eight-way argmax after fusion. Compare both swap directions and the share of errors that are too high (57% previously). Ordinal penalties can mainly help large mistakes, whereas 79% of errors are only one step away.

## Cut line and submission

- **Drop 6, then 5, then 4.** With under 10 experiment minutes, do only 1–2 if their inputs exist. Finish five folds before adding more screens. Skip a learned previous-stage embedding and end-to-end two-image training. Fusion already uses previous stage, and repeat pairs are scarce for a second encoder. Test 3's pretrained stride-8 features before adding a high-resolution backbone such as HRNet.
- **Check the clock.** One Nano run takes about 3,550 updates across five folds. The estimates assume 30–80 ms/update. Replace them with the first fold's elapsed time at the matching resolution multiplied by five. Stop experiments by **16:45 IST or GPU minute 45, whichever comes first**. Reserve more if the winning model needs a rerun.
- **Preserve the work.** `train.py` saves probabilities only. If deferring inference, add a local checkpoint save after each fold's final epoch. Use separate tags for partial runs and merge OOF rows by fold to avoid overwrites. For 4, use a distinct pixel cache name for previous images because `pixels()` keys only on name and size.
- **Lock choices on development.** Refit selected counts and light heads on development, average chosen fold models, and apply the tested fusion order using only each target's allowed inputs and own earlier history. No target fitting, selection or manual changes. Verify 680 unique requested IDs, valid stages, code and report, with no data in the ZIP.
