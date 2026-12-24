"""Builds the submission ZIP from an explicit list, then checks nothing supplied or trained slipped in."""
import hashlib, zipfile
from common import *
out = ROOT/'C_S_Deepak_Skylark_submission.zip'; bad = ('.onnx', '.pt', '.npz', '.npy', '.png', '.jpg', '.jpeg', '.log', '.zip')
files = [ROOT/f for f in ('README.md', 'requirements.txt', 'predictions.csv')]+sorted((ROOT/'src').glob('*.py'))+sorted((ROOT/'src').glob('*.sh'))+sorted((ROOT/'outputs').glob('run_*.json'))
files += [ROOT/'report'/f for f in ('build_report.py', 'data.json', 'text.json')]; names = {f: f.relative_to(ROOT).as_posix() for f in files}; names[ROOT/'report/report.pdf'] = 'report.pdf'
md5 = lambda p: hashlib.md5(p.read_bytes()).hexdigest(); supplied = {md5(p) for p in (ROOT/'data').rglob('*') if p.is_file() and p.suffix != '.zip'}
for f, n in names.items(): assert f.exists() and f.suffix.lower() not in bad and md5(f) not in supplied, n
p = pd.read_csv(ROOT/'predictions.csv'); t = pd.read_csv(ROOT/'data/evaluation-inputs/targets.csv'); assert set(p.observation_id) == set(t.observation_id) and p.stage.isin(STAGES).all()
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for f, n in names.items(): z.write(f, n)
print(out.name, f'{out.stat().st_size/1024:.0f} KB', *names.values(), sep='\n')
