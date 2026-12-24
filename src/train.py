"""Fine-tune a pretrained CNN with region-held-out folds.
python src/train.py --tag cx_rgb --mask none --folds 0 1 2 3 4
--mask none  : RGB only
--mask dim   : darken everything outside the target table's mask, so neighbouring tables count less
"""
import argparse, json, math, time, torch, timm
import torch.nn.functional as F
from common import *
a = argparse.ArgumentParser()
a.add_argument('--tag', required=True); a.add_argument('--model', default='convnext_nano.in12k_ft_in1k')
a.add_argument('--mask', choices=['none', 'dim'], default='none'); a.add_argument('--epochs', type=int, default=12)
a.add_argument('--folds', type=int, nargs='+', default=[0, 1, 2, 3, 4]); a.add_argument('--lr', type=float, default=2e-4)
a.add_argument('--h', type=int, default=H); a.add_argument('--w', type=int, default=W)
a.add_argument('--threads', type=int, default=10); a.add_argument('--seed', type=int, default=0)
a.add_argument('--predict', action='store_true', help='also predict the evaluation targets with each fold model')
A = a.parse_args(); torch.set_num_threads(A.threads); dev = 'cuda' if torch.cuda.is_available() else 'cpu'
OUT = ROOT/'outputs'; d = load_dev(); X = pixels(d, 'development', 'dev', A.h, A.w); X = torch.from_numpy(np.array(X)).to(dev); Y = torch.tensor(d.y.values)
mean = torch.tensor(MEAN).view(1, 3, 1, 1).to(dev); std = torch.tensor(STD).view(1, 3, 1, 1).to(dev)

def batch(X, idx, aug):
    b = X[torch.as_tensor(idx, device=dev)].permute(0, 3, 1, 2).float()/255
    x, m = b[:, :3], (b[:, 3:] > 0).float()
    if A.mask == 'dim': x = x*(.35+.65*m)
    if aug:
        n = len(x); r = lambda lo, hi: torch.rand(n, device=dev)*(hi-lo)+lo
        sx = r(.92, 1.08)*(1-2*(torch.rand(n, device=dev) < .5).float()); sy = r(.92, 1.08)*(1-2*(torch.rand(n, device=dev) < .5).float())
        z = torch.zeros(n, device=dev); th = torch.stack([torch.stack([sx, z, r(-.05, .05)], 1), torch.stack([z, sy, r(-.04, .04)], 1)], 1)
        x = F.grid_sample(x, F.affine_grid(th, x.shape, align_corners=False), padding_mode='reflection', align_corners=False)
        x = x*r(.75, 1.25).view(-1, 1, 1, 1); mu = x.mean((1, 2, 3), keepdim=True); x = ((x-mu)*r(.75, 1.25).view(-1, 1, 1, 1)+mu).clamp(0, 1)
    return (x-mean)/std

def predict(m, X, idx):
    m.eval(); o = []
    with torch.inference_mode(), torch.autocast(dev, enabled=dev == 'cuda'):
        for i in range(0, len(idx), 64):
            x = batch(X, idx[i:i+64], False); o.append((m(x).softmax(1)+m(x.flip(3)).softmax(1)).float().cpu()/2)
    return torch.cat(o).numpy()

oof = np.full((len(d), 8), np.nan); t0 = time.time(); ev = []
if A.predict:
    e = load_eval(); e = e[e.y.isna()].reset_index(drop=True); E = torch.from_numpy(np.array(pixels(e, 'evaluation-inputs', 'targets', A.h, A.w))).to(dev)
for k in A.folds:
    torch.manual_seed(A.seed+k); rng = np.random.default_rng(A.seed+k)
    tr, va = np.where(d.fold != k)[0], np.where(d.fold == k)[0]
    cw = 1/np.sqrt(np.bincount(d.y[tr], minlength=8)); cw = torch.tensor(cw/cw.mean(), dtype=torch.float32, device=dev)
    m = timm.create_model(A.model, pretrained=True, num_classes=8, drop_path_rate=.1).to(dev)
    opt = torch.optim.AdamW(m.parameters(), lr=A.lr, weight_decay=.05); B = 32; steps = len(tr)//B*A.epochs
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda i: min(1, (i+1)/60)*.5*(1+math.cos(math.pi*min(1, i/steps))))
    scaler = torch.amp.GradScaler(enabled=dev == 'cuda')
    for ep in range(A.epochs):
        m.train(); perm = rng.permutation(tr); L = 0
        for i in range(len(tr)//B):
            idx = np.sort(perm[i*B:(i+1)*B])
            with torch.autocast(dev, enabled=dev == 'cuda'):
                l = F.cross_entropy(m(batch(X, idx, True)), Y[idx].to(dev), weight=cw, label_smoothing=.1)
            scaler.scale(l).backward(); scaler.step(opt); g = scaler.get_scale(); scaler.update()
            if scaler.get_scale() >= g: sched.step()  # no schedule step when AMP skipped the update
            opt.zero_grad(); L += l.item()
        print(f'{A.tag} fold {k} epoch {ep+1}/{A.epochs} loss {L/(len(tr)//B):.3f} {time.time()-t0:.0f}s', flush=True)
    # The last epoch is always used: picking the best epoch on the held-out fold would inflate the score.
    oof[va] = predict(m, X, va); print(f'{A.tag} FOLD {k}', score(d.y[va], oof[va].argmax(1)), flush=True)
    if A.predict: ev.append(predict(m, E, np.arange(len(e))))
    if dev == 'cuda': torch.save({n: v.half() if v.is_floating_point() else v for n, v in m.state_dict().items()}, CACHE/f'weights_{A.tag}_fold{k}.pt')
    save_pred(f'fold{k}_{A.tag}', d.observation_id[va], oof[va], **({'targets': ev[-1]} if ev else {}))  # survives an interruption
ok = ~np.isnan(oof[:, 0]); r = score(d.y[ok], oof[ok].argmax(1)); print(A.tag, 'OOF', r, f'{ok.sum()} of {len(d)} rows, folds {A.folds}', flush=True)
save_pred(f'oof_{A.tag}', d.observation_id, oof)
if ev: save_pred(f'eval_{A.tag}', e.observation_id, np.mean(ev, 0))
json.dump(dict(vars(A), **r, seconds=round(time.time()-t0)), open(OUT/f'run_{A.tag}.json', 'w'), indent=1)
