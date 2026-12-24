"""Numbers behind every figure in the report, from held-out development predictions. Writes report/data.json.
Final = 12-run blend with site history at 0.5; with --pair a b: averaged half and half with the two-photo runs."""
import argparse, json
from common import *
from history import cv
from sklearn.metrics import f1_score, confusion_matrix
a = argparse.ArgumentParser(); a.add_argument('--pair', nargs='*', default=[]); A = a.parse_args()
RUNS = ['nano_none', 'nano_dim', 'nano_none_hi', 'nano_dim_hi', 'nano_none_s1', 'nano_dim_s1', 'nano_none_long', 'small_none_hi', 'small_dim_hi', 'small_none', 'small_none_s1', 'small_none_hi_s1']
d = load_dev(); lab = d.set_index('observation_id').y; y = d.y.values; L = lambda n: load_pred(f'oof_{n}', d.observation_id); P = lambda ns: np.mean([L(n) for n in ns], 0)
frozen = P(['lr_convnext_nano.in12k_ft_in1k', 'lr_resnet18.a1_in1k']); full = P(RUNS); one = cv(full, d, lab, .5, True)
steps = [('One frozen model + simple classifier', L('lr_convnext_nano.in12k_ft_in1k')), ('Average of two frozen models', frozen), ('+ earlier stage, same rule everywhere', cv(frozen, d, lab, .5, False)),
         ('+ earlier stage, learned per site', cv(frozen, d, lab, .5, True)), ('Fine-tune the image model (photo only)', L('nano_none')), ('Blend 12 fine-tuned runs (photo only)', full), ('+ earlier stage, learned per site ', one)]
f = one
if A.pair: f = (one+P(A.pair))/2; steps.append(('+ two-photo models', f))
g, c = f.argmax(1), f.max(1); hit = g == y; o = np.argsort(c); rg = [np.where(d.region_id == r)[0] for r in d.region_id.unique()]; rng = np.random.default_rng(0)
bs = [np.concatenate([rg[j] for j in rng.integers(0, len(rg), len(rg))]) for _ in range(500)]
out = dict(steps=[dict(name=n.strip(), **score(y, p.argmax(1))) for n, p in steps], f1=f1_score(y, g, average=None, labels=range(8)).round(3).tolist(), cm=confusion_matrix(y, g).tolist(),
           triage=[dict(check=k/100, acc=round(float(hit[o[int(k/100*len(o)):]].mean()), 4), caught=round(float((~hit[o[:int(k/100*len(o))]]).sum()/(~hit).sum()), 3)) for k in range(0, 41, 5)],
           site={s[:6]: [round(float(hit[d.site_id == s].mean()), 3), int((d.site_id == s).sum())] for s in d.site_id.unique()}, errors=int((~hit).sum()), adjacent=round(float((abs(g-y)[~hit] == 1).mean()), 3),
           acc_ci=np.quantile([hit[i].mean() for i in bs], [.025, .975]).round(3).tolist(), pair=A.pair)
q = d[d.previous_observation_id.notna()]; mv = np.zeros((8, 8), int); np.add.at(mv, (lab[q.previous_observation_id].values.astype(int), q.y.values), 1); e = load_eval(); e = e[e.y.isna()]
out['moves'] = mv.tolist(); out['targets'] = {s[:6]: int((e.site_id == s).sum()) for s in d.site_id.unique()}
(ROOT/'report').mkdir(exist_ok=True); json.dump(out, open(ROOT/'report/data.json', 'w'), indent=1); print(json.dumps(out)[:1800])
