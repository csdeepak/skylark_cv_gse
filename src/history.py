"""Experiment: combine image probabilities with the table's previous labelled stage.
weighted score = p(stage | image) * [P(stage | prev, gap) / P(stage)]^w, renormalised.
This is a tuned fusion score, not an exact Bayes posterior: class weighting and label smoothing change calibration.
Transitions are counted on training folds only. --site shrinks each site's own transitions toward the pooled ones.
python src/history.py <oof name> [...]   (several names are averaged)
"""
import sys
from common import *
WS = (0., .25, .5, .75, 1.)

def gapbin(g): return np.where(g.eq('1-7 days'), 0, 1)

def table(tr, lab, alpha=1.0, site=None, k=20):
    """Smoothed counts of prev->cur per gap bin; with `site`, a dict of site -> table shrunk toward the pooled one."""
    q = tr[tr.previous_observation_id.notna()]; pv = q.previous_observation_id.map(lab).astype(int).values
    pooled = np.full((8, 8), alpha/8); np.add.at(pooled, (pv, q.y.values), 1); pooled /= pooled.sum(1, keepdims=True)
    T = np.stack([pooled*10]*2); np.add.at(T, (gapbin(q.gap_category), pv, q.y.values), 1); T /= T.sum(2, keepdims=True)
    if not site: return T
    out = {}
    for s in tr.site_id.unique():
        i = (q.site_id == s).values; N = k*T.copy(); np.add.at(N, (gapbin(q.gap_category)[i], pv[i], q.y.values[i]), 1)
        out[s] = N/N.sum(2, keepdims=True)
    return out

def fuse(p, df, lab, T, prior, w):
    out = p.copy(); pv = df.previous_observation_id.map(lab); has = pv.notna().values
    g, v = gapbin(df.gap_category)[has], pv[has].astype(int).values
    r = np.stack([T[s][a, b] for s, a, b in zip(df.site_id[has], g, v)]) if isinstance(T, dict) else T[g, v]
    out[has] = p[has]*(r/prior)**w; return out/out.sum(1, keepdims=True)

def cv(p, d, lab, w, site):
    """Out-of-fold fused scores: every fold uses transitions from the other folds."""
    q = np.zeros_like(p)
    for k in range(5):
        tr, va = d[d.fold != k], (d.fold == k).values
        q[va] = fuse(p[va], d[va], lab, table(tr, lab, site=site), np.bincount(tr.y, minlength=8)/len(tr), w)
    return q

def nested(p, d, lab, site):
    """Weight for each fold chosen on the other four, so the reported score did not pick its own weight."""
    Q = {w: cv(p, d, lab, w, site) for w in WS}; out = np.zeros_like(p); ch = []
    for k in range(5):
        o, va = (d.fold != k).values, (d.fold == k).values
        w = max(WS, key=lambda w: score(d.y[o], Q[w][o].argmax(1))['macro_f1']); ch.append(w); out[va] = Q[w][va]
    return out, ch

if __name__ == '__main__':
    d = load_dev(); lab = d.set_index('observation_id').y; check_links(d, d)
    p = np.mean([load_pred(f'oof_{n}', d.observation_id) for n in sys.argv[1:]], 0)
    has = d.previous_observation_id.notna().values; big = d.site_id.str.startswith('s_dc43').values
    def show(n, q): print(f'{n:26}', score(d.y, q.argmax(1)), '| history rows', score(d.y[has], q[has].argmax(1)), '| s_dc43 acc', score(d.y[big], q[big].argmax(1))['acc'],
                          '| fold F1', [round(score(d.y[d.fold == k], q[(d.fold == k).values].argmax(1))['macro_f1'], 3) for k in range(5)])
    show('image only', p)
    for site in (False, True):
        for w in WS[1:]: show(f'site={site} w={w}', cv(p, d, lab, w, site))
        q, ch = nested(p, d, lab, site); show(f'site={site} nested', q); print('   weights chosen', ch)
