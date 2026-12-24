"""If a person checks the least certain tables, how accurate are the rest? Held-out development regions."""
import sys
from common import *
from history import nested
d = load_dev(); lab = d.set_index('observation_id').y; y = d.y.values; p = np.mean([load_pred(f'oof_{n}', d.observation_id) for n in sys.argv[1:]], 0)
q, _ = nested(p, d, lab, True); c = q.max(1); hit = q.argmax(1) == y; o = np.argsort(c)
for f in (0, .1, .2, .3): k = int(f*len(o)); print(f'check {f:.0%}: accuracy on the rest {hit[o[k:]].mean():.3f}, share of all errors caught {(~hit[o[:k]]).sum()/(~hit).sum():.2f}, confidence cut {c[o[k]]:.2f}')
print('mean confidence', c.mean().round(3), 'accuracy', hit.mean().round(3))
