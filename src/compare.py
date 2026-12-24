"""Compare saved runs on the same held-out regions. python src/compare.py a b a+b  ('+' averages runs)"""
import sys
from common import *
from history import nested
from sklearn.metrics import f1_score
d = load_dev(); lab = d.set_index('observation_id').y; big = d.site_id.str.startswith('s_dc43').values; y = d.y.values
print(f"{'setup':44}{'image only':>16}{'+ history (nested)':>22}{'s_dc43':>8}{'Raf':>6}{'Bra':>6}  fold F1 | weights")
for n in sys.argv[1:]:
    p = np.mean([load_pred(f'oof_{t}', d.observation_id) for t in n.split('+')], 0); q, w = nested(p, d, lab, True)
    a, b = score(y, p.argmax(1)), score(y, q.argmax(1)); f = f1_score(y, q.argmax(1), average=None, labels=range(8))
    ff = [round(score(y[d.fold == k], q[(d.fold == k).values].argmax(1))['macro_f1'], 3) for k in range(5)]
    print(f"{n:44}{a['acc']:8.4f}{a['macro_f1']:8.4f}{b['acc']:12.4f}{b['macro_f1']:10.4f}{score(y[big], q[big].argmax(1))['acc']:8.3f}{f[4]:6.3f}{f[5]:6.3f}  {ff} | {w}")
