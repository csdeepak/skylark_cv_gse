"""Exact submitted setting (12 runs, site history, fixed weight 0.5) and paired region bootstraps for the main comparisons."""
from common import *
from history import cv
from sklearn.metrics import f1_score, confusion_matrix
N = ['nano_none', 'nano_dim', 'nano_none_hi', 'nano_dim_hi', 'nano_none_s1', 'nano_dim_s1', 'nano_none_long']
S = ['small_none_hi', 'small_dim_hi', 'small_none', 'small_none_s1', 'small_none_hi_s1']
d = load_dev(); lab = d.set_index('observation_id').y; y = d.y.values; L = lambda n: load_pred(f'oof_{n}', d.observation_id)
P = lambda ns: np.mean([L(n) for n in ns], 0); H = lambda p, s=True, w=.5: cv(p, d, lab, w, s).argmax(1)
base = P(['lr_convnext_nano.in12k_ft_in1k', 'lr_resnet18.a1_in1k']); full = P(N+S)
R = {'frozen Nano': L('lr_convnext_nano.in12k_ft_in1k').argmax(1), 'frozen blend': base.argmax(1), 'frozen + pooled history': H(base, False), 'frozen + site history': H(base),
     'one fine-tuned Nano': L('nano_none').argmax(1), '12-run image only': full.argmax(1), 'FINAL 12-run + site history': H(full), 'Small only + history': H(P(S)),
     '4-run + history': H(P(['nano_none', 'nano_dim', 'small_none_hi', 'small_dim_hi']))}
for k, v in R.items(): print(f'{k:30}', score(y, v))
f = R['FINAL 12-run + site history']; print('F1 per stage', dict(zip(STAGES, f1_score(y, f, average=None, labels=range(8)).round(3).tolist())))
print(confusion_matrix(y, f)); print('site acc', d.assign(h=f == y).groupby(d.site_id.str[:6]).h.agg(['mean', 'size']).round(3).to_dict('index')); print('one stage away', (abs(f-y)[f != y] == 1).mean().round(3), 'errors', (f != y).sum())
q = d[d.previous_observation_id.notna()]; a = d.set_index('observation_id').loc[q.previous_observation_id]
print('links share table/region/fold', (a.table_id.values == q.table_id.values).all(), (a.region_id.values == q.region_id.values).all(), (a.fold.values == q.fold.values).all())
rg = [np.where(d.region_id == r)[0] for r in d.region_id.unique()]; rng = np.random.default_rng(0); I = [np.concatenate([rg[j] for j in rng.integers(0, len(rg), len(rg))]) for _ in range(1000)]
def ci(v): return np.quantile(v, [.025, .975]).round(4).tolist()
fa = np.array([(f == y)[i].mean() for i in I]); print('FINAL acc 95% interval over regions', ci(fa), 'F1', ci([f1_score(y[i], f[i], average='macro', labels=range(8)) for i in I[:300]]))
for A, B in [('frozen + site history', 'frozen + pooled history'), ('one fine-tuned Nano', 'frozen Nano'), ('FINAL 12-run + site history', '12-run image only'), ('FINAL 12-run + site history', 'one fine-tuned Nano'), ('4-run + history', 'FINAL 12-run + site history'), ('Small only + history', 'FINAL 12-run + site history')]:
    x = (R[A] == y).astype(int)-(R[B] == y); v = [x[i].mean() for i in I]; print(f'{A} minus {B}: {x.mean():+.4f}', ci(v))
x = np.mean([(L(a).argmax(1) == y).astype(int)-(L(b).argmax(1) == y) for a, b in (('nano_dim', 'nano_none'), ('nano_dim_hi', 'nano_none_hi'), ('nano_dim_s1', 'nano_none_s1'), ('small_dim_hi', 'small_none_hi'))], 0); print(f'dimming, 4 pairs, image only: {x.mean():+.4f}', ci([x[i].mean() for i in I]))
