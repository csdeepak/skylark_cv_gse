# Solar table construction stages from aerial photos
C S Deepak, Skylark Drones AI/ML Intern Assignment. The report and `predictions.csv` are uploaded separately. `project_video.mp4` is a 2-minute narrated walkthrough (AI voice).

## Approach
1. ConvNeXt networks (pretrained, from timm) are fine-tuned on the development photos. Every score comes from regions held out as a whole.
2. Twelve runs, each with five fold models, are averaged.
3. If a table was surveyed before, the probabilities are adjusted by how tables at that site usually progress, learned from development data only.

## Reproduce
Python 3.12, `pip install -r requirements.txt`. Unzip the supplied files to `data/development` and `data/evaluation-inputs`. Run from this folder.
```
python src/baseline.py                 # frozen features + logistic regression
bash src/gpu_train.sh                  # first six runs (paths at the top assume ~/sky)
python src/train.py --predict --tag nano_none_s1 --seed 100
python src/train.py --predict --tag nano_dim_s1 --mask dim --seed 100
python src/train.py --predict --tag nano_none_long --epochs 30
python src/train.py --predict --tag small_none --model convnext_small.in12k_ft_in1k --lr 1e-4
python src/train.py --predict --tag small_none_s1 --model convnext_small.in12k_ft_in1k --lr 1e-4 --seed 100
python src/train.py --predict --tag small_none_hi_s1 --model convnext_small.in12k_ft_in1k --lr 1e-4 --h 96 --w 768 --seed 100
python src/predict.py --runs nano_none nano_dim nano_none_hi nano_dim_hi nano_none_s1 nano_dim_s1 nano_none_long small_none_hi small_dim_hi small_none small_none_s1 small_none_hi_s1
```
Training needs a CUDA GPU. Exact settings and scores of every run are in `outputs/run_*.json`. Trained weights are not included.

## Files
| File | Purpose |
|---|---|
| `src/common.py` | loading, region-held-out folds, scoring, ID checks |
| `src/train.py`, `src/train_pair.py` | one-photo and two-photo training |
| `src/history.py`, `src/predict.py` | earlier-stage adjustment, final predictions |
| `src/final_eval.py`, `src/triage.py`, `src/errors.py` | scores with intervals, checking by confidence, error analysis |
| `src/check_predictions.py` | read-only checks of the final file |
| `src/report_data.py`, `report/` | numbers and figures in the report |
