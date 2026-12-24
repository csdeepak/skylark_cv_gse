"""Baseline: frozen ImageNet features + logistic regression, region-held-out."""
import sys, time, torch, timm
from common import *
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
torch.set_num_threads(5); name = sys.argv[1]; t = time.time()
d = load_dev(); X = pixels(d, 'development', 'dev')
m = timm.create_model(name, pretrained=True, num_classes=0).eval()
f = []
with torch.inference_mode():
    for i in range(0, len(X), 32):
        b = (np.asarray(X[i:i+32, ..., :3], 'float32')/255-MEAN)/STD
        f.append(m(torch.from_numpy(b).permute(0, 3, 1, 2)).numpy())
f = np.concatenate(f); p = np.zeros((len(d), 8))
for k in range(5):
    tr = (d.fold != k).values
    p[~tr] = make_pipeline(StandardScaler(), LogisticRegression(C=.01, max_iter=1000, class_weight='balanced')).fit(f[tr], d.y[tr]).predict_proba(f[~tr])
save_pred(f'oof_lr_{name}', d.observation_id, p)
print(name, score(d.y, p.argmax(1)), 'per fold', [score(d.y[d.fold == k], p[d.fold == k].argmax(1)) for k in range(5)], round(time.time()-t), 's')
