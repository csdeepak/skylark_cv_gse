"""Contact sheet of the most confident mistakes on held-out DEVELOPMENT images. Not to be shared: it contains supplied images."""
import sys
from common import *
from history import nested
from PIL import ImageDraw
from sklearn.metrics import confusion_matrix
d = load_dev(); lab = d.set_index('observation_id').y
p = np.mean([load_pred(f'oof_{n}', d.observation_id) for n in sys.argv[1:]], 0); q, _ = nested(p, d, lab, True)
d['p'], d['c'] = q.argmax(1), q.max(1); print(confusion_matrix(d.y, d.p)); b = d[d.p != d.y].sort_values('c', ascending=False)
print('errors', len(b), 'one stage away', round(((b.p-b.y).abs() == 1).mean(), 3), 'above .8 confidence', (b.c > .8).sum(), 'by site', b.site_id.str[:6].value_counts().to_dict())
b = b.head(22); s = Image.new('RGB', (1240, 11*90), 'white'); dr = ImageDraw.Draw(s)
for i, r in enumerate(b.itertuples()):
    x, y = (i % 2)*620, (i//2)*90; dr.text((x+4, y+2), f'label {STAGES[r.y]} | model {STAGES[r.p]} {r.c:.2f} | before: {STAGES[int(lab[r.previous_observation_id])] if isinstance(r.previous_observation_id, str) else "-"}', fill='black')
    s.paste(Image.open(ROOT/'data/development'/r.image_path).convert('RGB').resize((612, 70)), (x, y+16))
s.save(CACHE/'errors.png')
