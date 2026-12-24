"""Experiment: combine image probabilities with the table's previous labelled stage.
p(stage | image, prev) is proportional to p(stage | image) * [P(stage | prev, gap) / P(stage)]^w
Transitions are counted on training folds only, so no held-out region informs its own prior.
python src/history.py <oof name> [...]   (several names are averaged)
"""
import sys
from common import *

def gapbin(g): return np.where(g.eq('1-7 days'), 0, 1)

def table(tr, lab, alpha=1.0):
    """Counts of prev->cur, smoothed toward the pooled (all-gap) transitions."""
    q = tr[tr.previous_observation_id.notna()]; pv = q.previous_observation_id.map(lab).astype(int).values
    pooled = np.full((8, 8), alpha/8); np.add.at(pooled, (pv, q.y.values), 1); pooled /= pooled.sum(1, keepdims=True)
    T = np.stack([pooled*10]*2); np.add.at(T, (gapbin(q.gap_category), pv, q.y.values), 1)
    return T/T.sum(2, keepdims=True)

def fuse(p, df, lab, T, prior, w):
    out = p.copy(); pv = df.previous_observation_id.map(lab); has = pv.notna().values
    r = (T[gapbin(df.gap_category)[has], pv[has].astype(int).values]/prior)**w
    out[has] = p[has]*r; return out/out.sum(1, keepdims=True)

if __name__ == '__main__':
    d = load_dev(); lab = d.set_index('observation_id').y
    p = np.mean([np.load(CACHE/f'oof_{n}.npy') for n in sys.argv[1:]], 0); ok = ~np.isnan(p[:, 0])
    has = d.previous_observation_id.notna().values
    print('image only      ', score(d.y[ok], p[ok].argmax(1)), '| rows with history', score(d.y[ok & has], p[ok & has].argmax(1)))
    for w in (.25, .5, .75, 1.):
        q = np.zeros_like(p)
        for k in range(5):
            tr, va = d[d.fold != k], (d.fold == k).values
            q[va] = fuse(p[va], d[va], lab, table(tr, lab), np.bincount(tr.y, minlength=8)/len(tr), w)
        print(f'history w={w:<4}  ', score(d.y[ok], q[ok].argmax(1)), '| rows with history', score(d.y[ok & has], q[ok & has].argmax(1)))
    pv = d.previous_observation_id.map(lab)
    print('copy previous   ', '| rows with history', score(d.y[has], pv[has].astype(int)))
