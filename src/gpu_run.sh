#!/bin/bash
# Runs on the rented GPU machine, from ~/sky (src/ plus the two supplied archives). Delete the machine when finished.
set -e
cd ~/sky; mkdir -p data/development data/evaluation-inputs outputs/cache
python3 -c "
import zipfile
for z in ('development','evaluation-inputs'): zipfile.ZipFile(z+'.zip').extractall('data/'+z)"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH=$HOME/.local/bin:$PATH
uv venv -q --python 3.12 .venv; uv pip install -q --python .venv/bin/python torch torchvision timm scikit-learn pandas pillow
.venv/bin/python - <<'P'
import sys, torch; sys.path.insert(0, 'src')
from common import *
assert torch.cuda.is_available(); print(torch.cuda.get_device_name())
d = load_dev(); e = load_eval(); t = e[e.y.isna()].reset_index(drop=True)
for h, w in ((64, 512), (96, 768)): pixels(d, 'development', 'dev', h, w); pixels(t, 'evaluation-inputs', 'targets', h, w)
P
echo SETUP_OK
