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

The history weight was compared on the same folds it is reported on, so row 4 is slightly optimistic.
Running: fine-tuned ConvNeXt-Nano, with and without dimming pixels outside the mask (folds 0 and 1).
