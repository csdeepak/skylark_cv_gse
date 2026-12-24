# Skylark second review

**Proceed with a monitored run.** The corrected cloud rule clears the private VM. I found no obvious CUDA device or shape error. Both timm tags exist locally. Nine Python files compiled and both scripts passed Bash syntax checks. No data or GPU accessed. Scores and margins are reported measurements.

## Before launch

`gpu_train.sh:3–13` launches four Nano jobs then two 96×768 Small jobs with distinct tags and `--predict`. **Below four CPUs, clamp threads to one.** My three-CPU mock produced `--threads 0`, invalid for `torch.set_num_threads` (`train.py:16`). Even with preload and all six jobs forced to fail, the launcher signalled both rounds complete and exited 0. Propagate worker failures and check each PID. Until then, verify logs, `failed.txt` and fresh five-fold outputs.

## Fixes and remaining gaps

- **IDs.** `common.py:28–48` checks cache order, realigns predictions and rejects incomplete OOF scores. `train.py:61–67` saves each fold but omits target IDs there and fold assignments in aggregate OOF files. Use fresh tags. Partial reruns overwrite aggregates and their target averages pass finiteness checks.
- **Join and links.** `predict.py:25–31` enforces target sets, uniqueness and valid stages. Select only ID and stage and join explicitly by ID. `common.py:50–53` checks table and time on resolved links. Add same-fold checks and validate development links during final prediction too.
- **Training.** `train.py:26–28,56–57` skips scheduler advancement on AMP overflow. With vertical shift reduced to ±0.04, maximum crop stays inside measured margins horizontally (6.5% vs 11%) and vertically (6% vs 6.2%).
- **History.** `history.py:13–44` applies site shrinkage at 20. Reported macro F1 rose from 0.802 to 0.810, winning all five folds. Weight selection excludes the scored rows, but their labels informed the other folds' models and transition counts. Treat this as a development estimate. Guard unseen sites (`KeyError`) and batches without history (empty `np.stack`).

## Best use of the hour

Finish Nano and test the RGB/dim blend on saved predictions. Start Small if timings allow.
Idea 3 requires frozen ResNet features. Skip it if only probabilities are available.

GO
