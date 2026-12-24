"""The one planned comparison for the two-photo runs: submitted model against half submitted + half two-photo average."""
from common import *
from history import cv
from sklearn.metrics import f1_score
RUNS = ['nano_none', 'nano_dim', 'nano_none_hi', 'nano_dim_hi', 'nano_none_s1', 'nano_dim_s1', 'nano_none_long', 'small_none_hi', 'small_dim_hi', 'small_none', 'small_none_s1', 'small_none_hi_s1']
PAIR = ['pair_small', 'pair_small_s1', 'pair_dino']
d = load_dev(); y = d.y.values; L = lambda n: load_pred(f'oof_{n}', d.observation_id); m = lambda ns: np.mean([L(n) for n in ns], 0)
now = cv(m(RUNS), d, d.set_index('observation_id').y, .5, True); two = m(PAIR); new = (now+two)/2
for n, p in [*((r, L(r)) for r in PAIR+['single_dino', 'small_none_hi']), ('two-photo average', two), ('SUBMITTED', now), ('CANDIDATE', new)]: print(f'{n:20}', score(y, p.argmax(1)))
a, b = new.argmax(1), now.argmax(1); rg = [np.where(d.region_id == r)[0] for r in d.region_id.unique()]; rng = np.random.default_rng(0)
I = [np.concatenate([rg[j] for j in rng.integers(0, len(rg), len(rg))]) for _ in range(500)]; F = lambda i, p: f1_score(y[i], p[i], average='macro', labels=range(8))
da = [((a == y)[i].mean()-(b == y)[i].mean()) for i in I]; df = [F(i, a)-F(i, b) for i in I]
print('candidate minus submitted, 95% over regions: accuracy', np.quantile(da, [.025, .975]).round(4), 'F1', np.quantile(df, [.025, .975]).round(4))
print('changed rows', (a != b).sum(), 'fixed', ((a == y) & (b != y)).sum(), 'broken', ((a != y) & (b == y)).sum())
h = d.previous_observation_id.notna().values; print('with history', score(y[h], b[h]), '->', score(y[h], a[h])); print('no history  ', score(y[~h], b[~h]), '->', score(y[~h], a[~h]))
print('per site', {s[:6]: (round((b == y)[d.site_id == s].mean(), 3), round((a == y)[d.site_id == s].mean(), 3)) for s in d.site_id.unique()})
print('PASS' if (a == y).mean() > (b == y).mean() and F(np.arange(len(y)), a) > F(np.arange(len(y)), b) else 'KEEP SUBMITTED')
