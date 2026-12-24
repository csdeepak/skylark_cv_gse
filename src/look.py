"""Where does the model look? Three confident mistakes: hide one twelfth of the table at a time and measure how far the model's
own answer falls. Each photo is scored by the five-fold model that never saw its region. Output: report/examples.json (private: holds photos)."""
import base64, io, json, torch, timm
from common import *
from history import cv
RUNS = ['nano_none', 'nano_dim', 'nano_none_hi', 'nano_dim_hi', 'nano_none_s1', 'nano_dim_s1', 'nano_none_long', 'small_none_hi', 'small_dim_hi', 'small_none', 'small_none_s1', 'small_none_hi_s1']
torch.set_num_threads(6); d = load_dev(); y = d.y.values; lab = d.set_index('observation_id').y
p = cv(np.mean([load_pred(f'oof_{n}', d.observation_id) for n in RUNS], 0), d, lab, .5, True); g = p.argmax(1); c = p.max(1); prev = d.previous_observation_id.map(lab)
def top(l, m, k=1): return np.where((y == l) & (g == m))[0][np.argsort(-c[(y == l) & (g == m)])][:k]
pick = [top(6, 7)[0], top(5, 6)[0], top(4, 5)[0], top(0, 1)[0]]; out = []; X = pixels(d, 'development', 'dev', 96, 768)
for i in pick:
    m = timm.create_model('convnext_small.in12k_ft_in1k', num_classes=8).eval(); m.load_state_dict({k: v.float() for k, v in torch.load(ROOT/f'outputs/weights/weights_small_none_hi_fold{d.fold[i]}.pt', map_location='cpu').items()})
    x = np.array(X[i][..., :3], 'float32'); v = [x]
    for k in range(12): z = x.copy(); z[:, k*64:(k+1)*64] = x.mean((0, 1)); v.append(z)
    with torch.inference_mode(): q = m(torch.from_numpy((np.stack(v)/255-MEAN)/STD).permute(0, 3, 1, 2)).softmax(1).numpy()[:, g[i]]
    im = Image.fromarray(np.array(X[i][..., :3])); b = io.BytesIO(); im.save(b, 'JPEG', quality=88)
    out.append(dict(label=STAGES[y[i]], model=STAGES[g[i]], conf=round(float(c[i]), 3), before=STAGES[int(prev[i])] if prev[i] == prev[i] else None, one=round(float(q[0]), 3), drop=(q[0]-q[1:]).round(3).tolist(), img=base64.b64encode(b.getvalue()).decode()))
    print({k: v for k, v in out[-1].items() if k != 'img'})
json.dump(out, open(ROOT/'report/examples.json', 'w'))
