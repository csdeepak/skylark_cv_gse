"""Two-photo model: the current photo, the previous photo of the same table and its labelled stage, in one network.
python src/train_pair.py --tag pair_small --model convnext_small.in12k_ft_in1k --h 96 --w 768 --predict
--single : current photo only, for a like-for-like control with other backbones
History is hidden at random in training, so the model also learns to manage without it.
"""
import argparse, json, math, time, torch, timm
import torch.nn as nn, torch.nn.functional as F
from common import *
a = argparse.ArgumentParser(); a.add_argument('--tag', required=True); a.add_argument('--model', default='convnext_small.in12k_ft_in1k')
a.add_argument('--single', action='store_true'); a.add_argument('--epochs', type=int, default=12); a.add_argument('--lr', type=float, default=1e-4)
a.add_argument('--folds', type=int, nargs='+', default=[0, 1, 2, 3, 4]); a.add_argument('--h', type=int, default=96); a.add_argument('--w', type=int, default=768)
a.add_argument('--hide', type=float, default=.3); a.add_argument('--seed', type=int, default=0); a.add_argument('--threads', type=int, default=6)
a.add_argument('--predict', action='store_true'); A = a.parse_args(); torch.set_num_threads(A.threads)
dev = 'cuda' if torch.cuda.is_available() else 'cpu'; t0 = time.time()
mean = torch.tensor(MEAN).view(1, 3, 1, 1).to(dev); std = torch.tensor(STD).view(1, 3, 1, 1).to(dev)

def bundle(df, known, folder, name):
    """Photos of `known`, and for each row of df: its photo index, previous photo index (-1 if none), previous stage (8 if none)."""
    known = known.reset_index(drop=True); check_links(df, known); pos = {o: i for i, o in enumerate(known.observation_id)}
    X = torch.from_numpy(np.array(pixels(known, folder, name, A.h, A.w)[..., :3])).to(dev)
    cur = np.array([pos[o] for o in df.observation_id]); prv = np.array([pos.get(o, -1) if isinstance(o, str) else -1 for o in df.previous_observation_id])
    st = np.array([int(known.y[p]) if p >= 0 and known.y[p] == known.y[p] else 8 for p in prv]); prv[st == 8] = -1
    return X, torch.tensor(cur, device=dev), torch.tensor(prv, device=dev), torch.tensor(st, device=dev)

class Net(nn.Module):
    def __init__(s):
        super().__init__(); kw = dict(img_size=(A.h, A.w)) if A.model.startswith('vit') else {}
        s.enc = timm.create_model(A.model, pretrained=True, num_classes=0, drop_path_rate=.1, **kw); n = s.enc.num_features
        s.none = nn.Parameter(torch.zeros(n)); s.stage = nn.Embedding(9, 64); s.head = nn.Linear(n if A.single else 2*n+64, 8)
    def forward(s, x, xp, has, st):
        if A.single: return s.head(s.enc(x))
        f, g = s.enc(torch.cat([x, xp])).chunk(2); g = torch.where(has[:, None], f-g, s.none.expand_as(f).to(f.dtype))
        return s.head(torch.cat([f, g, s.stage(st)], 1))

def photo(x, aug):
    if aug:
        r = lambda lo, hi: (torch.rand(len(x), device=dev)*(hi-lo)+lo).view(-1, 1, 1, 1)
        x = x*r(.75, 1.25); mu = x.mean((1, 2, 3), keepdim=True); x = ((x-mu)*r(.75, 1.25)+mu).clamp(0, 1)
    return (x-mean)/std

def batch(B, idx, aug):
    X, cur, prv, st = B; i = torch.as_tensor(idx, device=dev); p, s = prv[i], st[i]; has = p >= 0
    if aug and not A.single: hide = torch.rand(len(i), device=dev) < A.hide; has = has & ~hide; s = torch.where(has, s, 8)
    g = lambda j: X[j].permute(0, 3, 1, 2).float()/255
    x = torch.cat([g(cur[i]), g(p.clamp(min=0))], 1)
    if aug:  # one shared geometry, so the two photos stay aligned
        n = len(i); r = lambda lo, hi: torch.rand(n, device=dev)*(hi-lo)+lo; f = lambda: 1-2*(torch.rand(n, device=dev) < .5).float()
        z = torch.zeros(n, device=dev); th = torch.stack([torch.stack([r(.92, 1.08)*f(), z, r(-.05, .05)], 1), torch.stack([z, r(.92, 1.08)*f(), r(-.04, .04)], 1)], 1)
        x = F.grid_sample(x, F.affine_grid(th, x.shape, align_corners=False), padding_mode='reflection', align_corners=False)
    return photo(x[:, :3], aug), photo(x[:, 3:], aug), has, s

def predict(m, B):
    m.eval(); o = []
    with torch.inference_mode(), torch.autocast(dev, enabled=dev == 'cuda'):
        for i in np.array_split(np.arange(len(B[1])), max(1, len(B[1])//64)):
            x, xp, h, s = batch(B, i, False); o.append((m(x, xp, h, s).softmax(1)+m(x.flip(3), xp.flip(3), h, s).softmax(1)).float().cpu()/2)
    return torch.cat(o).numpy()

d = load_dev(); D = bundle(d, d, 'development', 'dev'); Y = torch.tensor(d.y.values, device=dev); oof = np.full((len(d), 8), np.nan); ev = []
f = d.set_index('observation_id').fold; q = d[d.previous_observation_id.notna()]; assert (q.previous_observation_id.map(f).values == q.fold.values).all()
if A.predict: e = load_eval(); t = e[e.y.isna()].reset_index(drop=True); E = bundle(t, e, 'evaluation-inputs', 'evalall')
for k in A.folds:
    torch.manual_seed(A.seed+k); rng = np.random.default_rng(A.seed+k); tr, va = np.where(d.fold != k)[0], np.where(d.fold == k)[0]
    cw = 1/np.sqrt(np.bincount(d.y[tr], minlength=8)); cw = torch.tensor(cw/cw.mean(), dtype=torch.float32, device=dev)
    m = Net().to(dev); B = 32; steps = len(tr)//B*A.epochs; new = [p for n, p in m.named_parameters() if not n.startswith('enc.')]
    opt = torch.optim.AdamW([dict(params=m.enc.parameters()), dict(params=new, lr=A.lr*5)], lr=A.lr, weight_decay=.05)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda i: min(1, (i+1)/60)*.5*(1+math.cos(math.pi*min(1, i/steps)))); sc = torch.amp.GradScaler(enabled=dev == 'cuda')
    for ep in range(A.epochs):
        m.train(); perm = rng.permutation(tr); L = 0
        for i in range(len(tr)//B):
            idx = perm[i*B:(i+1)*B]
            with torch.autocast(dev, enabled=dev == 'cuda'): l = F.cross_entropy(m(*batch(D, idx, True)), Y[torch.as_tensor(idx, device=dev)], weight=cw, label_smoothing=.1)
            opt.zero_grad(); sc.scale(l).backward(); sc.step(opt); g = sc.get_scale(); sc.update(); L += l.item()
            if sc.get_scale() >= g: sched.step()
        print(f'{A.tag} fold {k} epoch {ep+1}/{A.epochs} loss {L/(len(tr)//B):.3f} {time.time()-t0:.0f}s', flush=True)
    oof[va] = predict(m, (D[0], *(z[torch.as_tensor(va, device=dev)] for z in D[1:]))); print(f'{A.tag} FOLD {k}', score(d.y[va], oof[va].argmax(1)), flush=True)
    if A.predict: ev.append(predict(m, E))
    if dev == 'cuda': torch.save({n: v.half() if v.is_floating_point() else v for n, v in m.state_dict().items()}, CACHE/f'weights_{A.tag}_fold{k}.pt')
    save_pred(f'fold{k}_{A.tag}', d.observation_id[va], oof[va], **({'targets': ev[-1]} if ev else {}))
ok = ~np.isnan(oof[:, 0]); r = score(d.y[ok], oof[ok].argmax(1)); print(A.tag, 'OOF', r, f'{ok.sum()} of {len(d)} rows', flush=True)
save_pred(f'oof_{A.tag}', d.observation_id, oof)
if ev: save_pred(f'eval_{A.tag}', t.observation_id, np.mean(ev, 0))
json.dump(dict(vars(A), **r, seconds=round(time.time()-t0)), open(ROOT/'outputs'/f'run_{A.tag}.json', 'w'), indent=1)
