# Lab notes (measured facts; the report's reasoning is Deepak's to write)

All scores: 5 folds, whole regions held out, development data only.

## Data
- 2,395 labelled observations, 845 tables, 69 regions, 4 sites. 680 targets in 56 regions.
- Targets share all 4 sites with development but no region and no table. Hence region-held-out folds.
- Smallest class Auguring (150), largest Module Completed (500).
- 573 of 680 targets have an earlier labelled observation.
- In development, 48% of repeat visits keep the same stage and 1.5% go backwards (label noise or rework).
- Piling -> Module Completed happens 53 times: some sites skip labelled middle stages, so stages can jump.
- Crops often include parts of neighbouring tables at a different stage.

## Experiments
| # | Setup | Accuracy | Macro F1 |
|---|---|---|---|
| 0 | Always predict Module Completed | 0.209 | 0.043 |
| 1 | Frozen ResNet18 + logistic regression | 0.798 | 0.761 |
| 2 | Frozen ConvNeXt-Nano + logistic regression | 0.806 | 0.771 |
| 3 | Average of 1 and 2 | 0.820 | 0.787 |
| 4 | 3 + previous-stage history, weight 0.5 | 0.836 | 0.806 |
| 5 | Copy the previous stage (rows with history only) | 0.484 | 0.462 |

Row 4 is a development result tuned on the same folds, so its optimism is unknown. Rows 6 and 7 choose the weight
for each fold on the other four folds.

| # | Setup (image model = row 3) | Accuracy | Macro F1 |
|---|---|---|---|
| 6 | Pooled history, weight chosen on other folds | 0.833 | 0.802 |
| 7 | Site-specific history shrunk to pooled (k=20), weight chosen on other folds | 0.840 | 0.810 |

Row 7 beats row 6 in all five folds. The idea came from Codex; k=20 was fixed in advance, not tuned.
Laptop fine-tuning pilot was stopped part-way and gave no result.

## Error analysis of row 4 (392 errors)
- 79% of errors are one stage away; 57% are too high.
- F1 per stage: Not Started .905, Auguring .779, Piling .795, Piling Cap .774, Rafter .634, Bracing .681,
  Purlin .898, Module Completed .982.
- Largest single confusion: true Rafter predicted Bracing (48 of 200); the reverse happens 37 times of 246.
- Accuracy by site ranges from .761 (s_dc43, also the source of 374 of 680 targets) to .941 (s_d96f).
- 58 of 1,468 confident predictions (above 0.8) are wrong. They are worth inspecting; that alone does not make them label errors.

## Review by Codex before the GPU run
- No leakage or image-label mismatch found. Fixed: IDs now travel with every cache and prediction, each finished
  fold is saved, and the schedule no longer advances on skipped AMP steps.
- Codex warned that augmentation might hide a table's end. Measured: tables have at least 11% margin at both ends and
  the most a view can lose is 6.5%, so ends stay visible. Vertical shift was cut from 8% to 4% to stay inside the 6.2% margin.

## Fine-tuning on a rented H100 (private VM, deleted afterwards)
12 epochs, AdamW, flips, small zoom and shift, brightness and contrast, label smoothing 0.1, last epoch always used.
History = site-specific, weight for each fold chosen on the other four folds.

| Run | Image only acc / F1 | With history acc / F1 |
|---|---|---|
| ConvNeXt-Nano 64x512, RGB, seed 0 | .888 / .862 | .895 / .872 |
| same, seed 100 | .876 / .849 | .881 / .855 |
| ConvNeXt-Nano 64x512, outside mask dimmed, seed 0 | .883 / .859 | .893 / .870 |
| same, seed 100 | .873 / .845 | .888 / .864 |
| ConvNeXt-Nano 96x768, RGB | .883 / .857 | .889 / .864 |
| ConvNeXt-Nano 96x768, dimmed | .881 / .855 | .891 / .866 |
| ConvNeXt-Nano 64x512, RGB, 30 epochs | .882 / .857 | .885 / .859 |
| EfficientNetV2-S 64x512, RGB | .840 / .809 | .853 / .823 |
| ConvNeXt-Small 64x512, RGB, seed 0 | .888 / .864 | .889 / .864 |
| same, seed 100 | .889 / .864 | .892 / .866 |
| ConvNeXt-Small 96x768, RGB, seed 0 | .894 / .870 | .899 / .876 |
| same, seed 100 | .895 / .872 | .900 / .877 |
| ConvNeXt-Small 96x768, dimmed | .889 / .864 | .892 / .868 |
| **Equal blend of all 12 ConvNeXt runs (final)** | **.898 / .873** | **.900 / .875** |
| Blend of the 5 Small runs | .899 / .873 | .902 / .878 |
| Blend of 2 Nano 64x512 + 2 Small 96x768 | .895 / .870 | .903 / .880 |

- Changing only the seed moved Nano by about 1.1 points of accuracy, as much as most gaps in this table.
- Dimming outside the mask did not help. Larger input helped Small slightly (two seeds each) but not Nano.
- The final rule (equal blend of every ConvNeXt run) was fixed before round 4 finished and before any 12-run blend was
  scored. Two smaller blends score a little higher; they were not switched to, because the gaps are within noise.
- Final predictions use history weight 0.5, the default since the first history experiment.

## Error analysis (blend of 4 runs, 233 errors)
- 79% are one stage away. Rafter -> Bracing 47, Bracing -> Rafter 30, Piling -> Piling Cap 23.
- 156 of 233 errors are at site s_dc43.
- Top 22 most confident errors, viewed on development images only: several Bracing labels show visible purlins (possible
  label errors); some are partly finished tables, where the model reports work that has not reached the whole table
  (holes along only part of a Not Started table; missing modules on a Purlin table). No labels were changed.

## Second GPU session (24 Dec, from 12:52 PM): two-photo models
Rule written at 12:58 PM, before any fold of these runs had a score:
- Runs: pair_small, pair_small_s1, pair_dino (current photo, earlier photo and earlier stage). single_dino is a control and is not blended.
- Candidate = half the submitted model (12 runs, site history at 0.5) + half the plain average of the three two-photo runs.
- Use the candidate only if both accuracy and macro F1 go up on the same held-out regions. No other mix will be tried for submission.

## Corrections after Codex's third review
- The exact submitted setting (fixed weight 0.5) scores .904 / .881 (`src/final_eval.py`). The .900 / .875 above lets each fold pick its own weight.
- Dimming outside the mask: -0.3 points over four matched pairs, 95% interval -1.0 to 0.3. It did not help, and we cannot say it hurts.
- Larger input helped Small (+0.5, +0.6) but not Nano (-0.5, -0.2).

### Result, 1:10 PM: keep the submitted model
| Model | Accuracy | Macro F1 |
|---|---|---|
| pair_small / pair_small_s1 / pair_dino | .892 / .894 / .892 | .867 / .870 / .865 |
| single_dino (control, one photo) | .889 | .862 |
| Average of the three two-photo runs | .900 | .876 |
| **Submitted model** | **.904** | **.881** |
| Candidate (half and half) | .903 | .879 |

Candidate minus submitted: -0.1 points, 95% interval -0.9 to 0.8. 53 answers changed, 23 fixed and 25 broken. The rule needed both
scores to rise, so nothing changes. Earlier photos did not add to what the current photo and the earlier stage already give.

## Printed output of src/final_eval.py (24 Dec)
```
FINAL 12-run + site history    {'acc': 0.904, 'macro_f1': 0.8806}
FINAL acc 95% interval over regions [0.8765, 0.9308] F1 [0.8518, 0.9065]
frozen + site history minus frozen + pooled history: +0.0054 [0.0009, 0.0097]
one fine-tuned Nano minus frozen Nano: +0.0818 [0.0631, 0.1]
FINAL 12-run + site history minus 12-run image only: +0.0063 [-0.0004, 0.0138]
FINAL 12-run + site history minus one fine-tuned Nano: +0.0163 [0.0065, 0.0264]
4-run + history minus FINAL 12-run + site history: +0.0013 [-0.0034, 0.0063]
Small only + history minus FINAL 12-run + site history: +0.0013 [-0.0056, 0.0083]
dimming, 4 pairs, image only: -0.0033 [-0.0101, 0.0032]
```
