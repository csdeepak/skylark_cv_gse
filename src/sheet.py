"""Contact sheet of DEVELOPMENT images only, 6 per stage."""
from common import *
from PIL import ImageDraw
d = load_dev(); s = Image.new('RGB', (1240, 8*3*72+8*16), 'white'); dr = ImageDraw.Draw(s); y = 0
for k, n in enumerate(STAGES):
    dr.text((4, y+2), n, fill='black'); y += 16
    g = d[d.y == k].sample(6, random_state=3)
    for j, r in enumerate(g.itertuples()):
        s.paste(Image.open(ROOT/'data/development'/r.image_path).convert('RGB').resize((612, 70)), ((j % 2)*620, y+(j//2)*72))
    y += 216
s.save(CACHE/'sheet.png')
