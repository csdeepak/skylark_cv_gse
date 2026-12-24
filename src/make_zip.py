"""Fills submit/ with the three files the form asks for: predictions.csv, the report PDF and a ZIP of the code and the project video.
The ZIP comes from an explicit list, and anything supplied or trained is refused."""
import hashlib, shutil, zipfile
from common import *
(ROOT/'submit').mkdir(exist_ok=True); out = ROOT/'submit/C_S_Deepak_source_code.zip'; bad = ('.onnx', '.pt', '.npz', '.npy', '.png', '.jpg', '.jpeg', '.log', '.zip')
files = [ROOT/f for f in ('README.md', 'requirements.txt')]+sorted((ROOT/'src').glob('*.py'))+sorted((ROOT/'src').glob('*.sh'))+sorted((ROOT/'outputs').glob('run_*.json'))
files += [ROOT/'report'/f for f in ('build_report.py', 'export_figures.py', 'data.json', 'text.json')]+sorted((ROOT/'docs').glob('*.svg')); names = {f: f.relative_to(ROOT).as_posix() for f in files}
md5 = lambda p: hashlib.md5(p.read_bytes()).hexdigest(); supplied = {md5(p) for p in (ROOT/'data').rglob('*') if p.is_file() and p.suffix != '.zip'}
for f, n in names.items(): assert f.exists() and f.suffix.lower() not in bad and md5(f) not in supplied, n
p = pd.read_csv(ROOT/'predictions.csv'); t = pd.read_csv(ROOT/'data/evaluation-inputs/targets.csv'); assert set(p.observation_id) == set(t.observation_id) and p.stage.isin(STAGES).all()
names[ROOT/'brag-output/brag.mp4'] = 'project_video.mp4'; names[ROOT/'docs/demo.jpg'] = 'docs/demo.jpg'; names[ROOT/'report/report.pdf'] = 'report/report.pdf'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for f, n in names.items(): z.write(f, n)
n = len(__import__('pypdf').PdfReader(ROOT/'report/report.pdf').pages); assert n <= 2, f'report has {n} pages'
shutil.copy2(ROOT/'predictions.csv', ROOT/'submit/predictions.csv'); shutil.copy2(ROOT/'report/report.pdf', ROOT/'submit/C_S_Deepak_report.pdf')
print(out.name, f'{out.stat().st_size/1024:.0f} KB', *names.values(), sep='\n')
