"""Read-only checks of predictions.csv: format, exact reproduction, agreement with each table's supplied history, and stage mix. Changes nothing."""
from common import *
from history import table, fuse, cv
RUNS = ['nano_none', 'nano_dim', 'nano_none_hi', 'nano_dim_hi', 'nano_none_s1', 'nano_dim_s1', 'nano_none_long', 'small_none_hi', 'small_dim_hi', 'small_none', 'small_none_s1', 'small_none_hi_s1']
d, e = load_dev(), load_eval(); t = e[e.y.isna()].reset_index(drop=True); lab = e[e.y.notna()].set_index('observation_id').y; dl = d.set_index('observation_id').y
c = pd.read_csv(ROOT/'predictions.csv'); ids = pd.read_csv(ROOT/'data/evaluation-inputs/targets.csv'); S = {s: i for i, s in enumerate(STAGES)}
print('rows', len(c), 'columns', list(c.columns), 'same IDs and order as targets.csv', c.observation_id.tolist() == ids.observation_id.tolist(), 'duplicates', c.observation_id.duplicated().sum(), 'blanks', c.isna().sum().sum())
q = fuse(np.mean([load_pred(f'eval_{r}', t.observation_id) for r in RUNS], 0), t, lab, table(d, dl, site=True), np.bincount(d.y, minlength=8)/len(d), .5)
p = c.set_index('observation_id').stage.map(S)[t.observation_id].values; print('identical to what the saved models give', (p == q.argmax(1)).all())
D = cv(np.mean([load_pred(f'oof_{r}', d.observation_id) for r in RUNS], 0), d, dl, .5, True); g = D.argmax(1)
for n, pr, pv in (('targets', p, t.previous_observation_id.map(lab).values), ('development, true labels', d.y.values, d.previous_observation_id.map(dl).values), ('development, model', g, d.previous_observation_id.map(dl).values)):
    h = pd.notna(pv); x = pr[h]-pv[h].astype(int); print(f'{n:26} with history {h.sum()}: backwards {(x < 0).sum()} ({(x < 0).mean():.1%}), same {(x == 0).mean():.1%}, forward {(x > 0).mean():.1%}')
print(pd.DataFrame({'targets': np.bincount(p, minlength=8), 'targets %': np.bincount(p, minlength=8)/len(p)*100, 'development %': np.bincount(d.y, minlength=8)/len(d)*100}, index=STAGES).round(1).to_string())
print('mean confidence: targets', q.max(1).mean().round(3), 'development', D.max(1).mean().round(3), '| below .5: targets', (q.max(1) < .5).sum(), f'{(q.max(1) < .5).mean():.1%}', 'development', f'{(D.max(1) < .5).mean():.1%}')
for k, s in enumerate(sorted(d.site_id.unique())): a, b = (t.site_id == s).values, (d.site_id == s).values; print(s[:6], 'targets', a.sum(), 'confidence', q[a].max(1).mean().round(3), '| development confidence', D[b].max(1).mean().round(3), 'real accuracy', (g == d.y)[b].mean().round(3))
