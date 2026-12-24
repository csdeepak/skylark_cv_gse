# Reading solar farm construction stages from the air

Give it one aerial photo of a solar table, and it names how far construction has got, from bare ground to finished panels.

**90.4% accuracy · 0.881 macro F1**, measured on whole regions the model never trained on.

[**Demo video**](https://drive.google.com/file/d/1L5S_dQudCRt83bYVuZ5uOtujGp8QqItP/view?usp=sharing) · [**Report (PDF, 2 pages)**](report/report.pdf) · [**Run it**](#run-it)

[![Final screen of the demo video, with four lessons and the 90.4% result](docs/demo.jpg)](https://drive.google.com/file/d/1L5S_dQudCRt83bYVuZ5uOtujGp8QqItP/view?usp=sharing)

## The task

Name the highest stage finished across the **whole** table. One missing panel means the table is still at Purlin.

![The eight stages: Not Started, Auguring, Piling, Piling Cap, Rafter, Bracing, Purlin, Module Completed](docs/stages.svg)

## How it works

![A photo goes through a fine-tuned ConvNeXt to eight stage scores, which are averaged over 12 runs and adjusted by the table's earlier survey](docs/pipeline.svg)

1. **Look at the photo.** ConvNeXt networks, pretrained on everyday photos and fine-tuned on solar tables, score each stage.
2. **Average 12 runs.** One run can be lucky by a full point, so no single run is trusted.
3. **Use the table's past.** If the table was surveyed before, the scores shift towards what usually comes next at that site:

   `score = photo score × √( P(stage | site, earlier stage, survey gap) / P(stage) )`

   With no earlier survey, the photo decides alone.

## Results

![Accuracy and macro F1 rise from 80.6% and 0.771 for one frozen network to 90.4% and 0.881 for the final model](docs/results.svg)

| Model | Accuracy | Macro F1 |
|---|---:|---:|
| Two frozen networks + site history | 84.2% | 0.813 |
| **12 fine-tuned runs + site history (final)** | **90.4%** | **0.881** |
| Three two-photo runs, averaged | 90.0% | 0.876 |
| Final and two-photo, mixed equally | 90.3% | 0.879 |

The two-photo networks also saw the table's earlier photo. The rule, set before their first score, was to switch only if both metrics rose. They did not, so the simpler model stayed.

### Why these scores are a fair test

Neighbouring tables look alike, and the same table appears on several days. So each of the five tests hides whole regions.

![Five tests, each hiding a different set of regions](docs/folds.svg)

Resampling the regions gives a 95% range of about 88% to 93%. The hardest site scores 85.5%.

## Where it goes wrong

189 of the 230 errors are just one stage off. The hardest call is Rafter or Bracing, where the difference is one thin diagonal brace.

| Every stage | The hardest pair |
|---|---|
| ![Confusion matrix with F1 for each stage](docs/confusion.svg) | ![Rafter and Bracing differ by a thin diagonal brace](docs/rafter_bracing.svg) |

## Using it on site

The model's confidence shows which photos to check. In a simulated review, sending the least certain fifth to a person covers 72% of the errors. The rest are 96.7% correct.

![Flag 479 photos holding 166 errors, accept 1,916 with 64 errors](docs/review.svg)

## Run it

You need Python 3.12 and, for training, a CUDA GPU. The dataset belongs to Skylark Drones and is **not** in this repository, and neither are the trained weights.

```bash
pip install -r requirements.txt
# unzip the supplied files into data/development and data/evaluation-inputs
```

**1. Simple starting point**

```bash
python src/baseline.py
```

**2. Train the 12 runs**

```bash
bash src/gpu_train.sh        # six runs; expects the project at ~/sky
SMALL="--model convnext_small.in12k_ft_in1k --lr 1e-4"
python src/train.py --predict --tag nano_none_s1 --seed 100
python src/train.py --predict --tag nano_dim_s1 --mask dim --seed 100
python src/train.py --predict --tag nano_none_long --epochs 30
python src/train.py --predict --tag small_none $SMALL
python src/train.py --predict --tag small_none_s1 $SMALL --seed 100
python src/train.py --predict --tag small_none_hi_s1 $SMALL --h 96 --w 768 --seed 100
```

**3. Write and check `predictions.csv`**

```bash
python src/predict.py --runs nano_none nano_dim nano_none_hi nano_dim_hi nano_none_s1 nano_dim_s1 nano_none_long \
                             small_none_hi small_dim_hi small_none small_none_s1 small_none_hi_s1
python src/check_predictions.py
```

<details>
<summary>Optional: the two-photo experiment and the score intervals</summary>

```bash
bash src/gpu_pair.sh         # two-photo runs; expects the project at ~/sky
python src/pair_eval.py      # the one planned comparison
python src/final_eval.py     # final scores with 95% intervals
```

</details>

## What is where

| Path | What it holds |
|---|---|
| [`src/common.py`](src/common.py) | Loading, region-held-out folds, scoring and ID checks |
| [`src/train.py`](src/train.py), [`src/train_pair.py`](src/train_pair.py) | One-photo and two-photo training |
| [`src/history.py`](src/history.py), [`src/predict.py`](src/predict.py) | Earlier-stage adjustment and final predictions |
| [`src/final_eval.py`](src/final_eval.py), [`src/errors.py`](src/errors.py), [`src/triage.py`](src/triage.py) | Scores, error analysis and checking by confidence |
| [`outputs/`](outputs) | Settings and scores of every training run |
| [`report/`](report), [`brag-output/`](brag-output) | Sources of the report and the video |
| [`notes/`](notes) | Lab notes and review notes |

## Notes

- **Rules followed:** evaluation photos were never used for training or model choice, and no prediction was edited by hand.
- **Drawings:** every image here is a drawing or a chart. No supplied photo is shown.
- **AI tools:** Claude Code wrote most of the code, ran the experiments and drafted the report under my direction. OpenAI Codex reviewed the work and suggested the per-site history. The video uses an AI voice.

Built by **C S Deepak** for the Skylark Drones AI/ML Intern Assignment, December 2026, with PyTorch, timm and scikit-learn.
