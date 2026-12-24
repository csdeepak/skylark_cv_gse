"""Write predictions.csv for the evaluation targets.
python src/predict.py --baseline                 frozen features + logistic regression, fitted on all development data
python src/predict.py --runs tagA tagB           average the fold models saved by train.py --predict
  add --pair tagC tagD                           mix in two-photo runs from train_pair.py --predict
Only each target's own image, metadata and supplied earlier label are used. No prediction is edited by hand.
"""
import argparse
from common import *
from history import table, fuse
a = argparse.ArgumentParser(); a.add_argument('--baseline', action='store_true'); a.add_argument('--runs', nargs='*', default=[])
a.add_argument('--pair', nargs='*', default=[], help='two-photo runs, averaged and mixed half and half'); a.add_argument('--w', type=float, default=.5, help='history weight, chosen on development folds'); A = a.parse_args()
d = load_dev(); e = load_eval(); t = e[e.y.isna()].reset_index(drop=True); ps = []
if A.baseline:
    import torch, timm
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    torch.set_num_threads(4)
    def feats(m, X):
        with torch.inference_mode():
            return np.concatenate([m(torch.from_numpy((np.asarray(X[i:i+32, ..., :3], 'float32')/255-MEAN)/STD).permute(0, 3, 1, 2)).numpy() for i in range(0, len(X), 32)])
    for n in ('resnet18.a1_in1k', 'convnext_nano.in12k_ft_in1k'):
        m = timm.create_model(n, pretrained=True, num_classes=0).eval()
        c = make_pipeline(StandardScaler(), LogisticRegression(C=.01, max_iter=1000, class_weight='balanced')).fit(feats(m, pixels(d, 'development', 'dev')), d.y)
        ps.append(c.predict_proba(feats(m, pixels(t, 'evaluation-inputs', 'targets'))))
ids = pd.read_csv(ROOT/'data/evaluation-inputs/targets.csv'); assert set(ids.observation_id) == set(t.observation_id)
ps += [load_pred(f'eval_{r}', t.observation_id) for r in A.runs]; check_links(t, e)
lab = e[e.y.notna()].set_index('observation_id').y
q = fuse(np.mean(ps, 0), t, lab, table(d, d.set_index("observation_id").y, site=True), np.bincount(d.y, minlength=8)/len(d), A.w)
if A.pair: q = (q+np.mean([load_pred(f'eval_{r}', t.observation_id) for r in A.pair], 0))/2
t['stage'] = [STAGES[i] for i in q.argmax(1)]
out = ids.merge(t[['observation_id', 'stage']], how='left', validate='1:1'); assert out.stage.isin(STAGES).all()
out.to_csv(ROOT/'predictions.csv', index=False)
print(t.stage.value_counts().reindex(STAGES).to_dict())
