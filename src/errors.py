"""Where the fused model fails, on held-out development regions. python src/errors.py <oof> [...]"""
import sys
from common import *
from history import table, fuse
from sklearn.metrics import confusion_matrix, f1_score
d = load_dev(); lab = d.set_index('observation_id').y
p = np.mean([load_pred(f'oof_{n}', d.observation_id) for n in sys.argv[1:]], 0); q = p.copy()
for k in range(5):
    tr, va = d[d.fold != k], (d.fold == k).values
    q[va] = fuse(p[va], d[va], lab, table(tr, lab), np.bincount(tr.y, minlength=8)/len(tr), .5)
ok = ~np.isnan(p[:, 0]); d = d[ok].copy(); d['p'] = q[ok].argmax(1); d['conf'] = q[ok].max(1); d['hit'] = d.p == d.y
print('rows true, cols predicted\n', confusion_matrix(d.y, d.p, labels=range(8)))
print('F1 per stage', dict(zip(STAGES, f1_score(d.y, d.p, average=None, labels=range(8)).round(3))))
bad = d[~d.hit]; print('errors', len(bad), '| one stage away', round(((bad.p-bad.y).abs() == 1).mean(), 3), '| too high', round((bad.p > bad.y).mean(), 3))
print('accuracy by site', d.groupby(d.site_id.str[:6]).hit.agg(['mean', 'size']).round(3).to_dict('index'))
print('accuracy by history', d.groupby(d.previous_observation_id.notna()).hit.mean().round(3).to_dict())
print('confident (>0.8) errors', int((bad.conf > .8).sum()), 'of', int((d.conf > .8).sum()), 'confident predictions')
