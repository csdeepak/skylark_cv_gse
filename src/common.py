"""Shared loading, region-held-out folds and scoring."""
import numpy as np, pandas as pd
from pathlib import Path
from PIL import Image
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import accuracy_score, f1_score
ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'outputs' / 'cache'
STAGES = ['Not Started', 'Auguring', 'Piling', 'Piling Cap', 'Rafter', 'Bracing', 'Purlin', 'Module Completed']
H, W = 64, 512
MEAN = np.array([.485, .456, .406], 'float32'); STD = np.array([.229, .224, .225], 'float32')

def load_dev():
    d = pd.read_csv(ROOT / 'data/development/observations.csv')
    d['y'] = d.stage.map({s: i for i, s in enumerate(STAGES)})
    # Evaluation regions never appear in development, so whole regions are held out here too.
    d['fold'] = -1
    cv = StratifiedGroupKFold(5, shuffle=True, random_state=42)
    for k, (_, va) in enumerate(cv.split(d, d.y, d.region_id)):
        d.loc[va, 'fold'] = k
    return d

def load_eval():
    e = pd.read_csv(ROOT / 'data/evaluation-inputs/observations.csv')
    e['y'] = e.stage.map({s: i for i, s in enumerate(STAGES)})
    return e

def pixels(df, folder, name, h=H, w=W):
    """RGB + mask as uint8 (N,h,w,4), cached on disk."""
    f = CACHE / f'{name}_{h}x{w}.npy'; g = f.with_suffix('.ids'); ids = '\n'.join(df.observation_id)
    if f.exists() and g.exists() and g.read_text() == ids: return np.load(f, mmap_mode='r')
    out = np.zeros((len(df), h, w, 4), 'uint8')
    for i, r in enumerate(df.itertuples()):
        out[i, ..., :3] = Image.open(ROOT / 'data' / folder / r.image_path).convert('RGB').resize((w, h), Image.BICUBIC)
        out[i, ..., 3] = Image.open(ROOT / 'data' / folder / r.mask_path).convert('L').resize((w, h), Image.NEAREST)
    CACHE.mkdir(parents=True, exist_ok=True); np.save(f, out); g.write_text(ids)
    return out

def save_pred(name, ids, p, **extra):
    np.savez(CACHE / f'{name}.npz', ids=np.array(list(ids), dtype=str), p=p, **extra)

def load_pred(name, ids, complete=True):
    """Probabilities re-ordered to `ids`, so a different file order can never attach them to the wrong table."""
    z = np.load(CACHE / f'{name}.npz'); pos = {i: k for k, i in enumerate(z['ids'])}
    assert len(pos) == len(z['ids']) and set(pos) == set(ids), f'{name}: observation IDs do not match'
    p = z['p'][[pos[i] for i in ids]]
    assert not complete or np.isfinite(p).all(), f'{name}: some folds are missing'
    return p

def check_links(df, known):
    """Every earlier observation must be the same table at an earlier survey."""
    a = known.set_index('observation_id'); q = df[df.previous_observation_id.isin(a.index)]; b = a.loc[q.previous_observation_id]
    assert (b.table_id.values == q.table_id.values).all() and (b.survey_index.values < q.survey_index.values).all()

def score(y, p):
    return dict(acc=round(accuracy_score(y, p), 4), macro_f1=round(f1_score(y, p, average='macro', labels=range(8), zero_division=0), 4))
