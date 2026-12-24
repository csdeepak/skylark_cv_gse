"""Saves the report's drawings and charts as SVG files in docs/ for the README. No supplied image is used."""
import re
import build_report as b
DOCS = b.R.parent/'docs'
for name, fig in dict(stages=b.stages, pipeline=b.pipeline, results=b.progress, confusion=b.heat, rafter_bracing=b.closeup, review=b.review, folds=b.folds).items():
    s = fig(); w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups()); p = 14
    s = re.sub(r'<svg [^>]*?role="img"', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-p} {-p} {w+2*p} {h+2*p}" width="{(w+2*p)*1.4:.0f}" font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img"', s, count=1)
    s = s.replace('>', f'><rect x="{-p}" y="{-p}" width="{w+2*p}" height="{h+2*p}" rx="8" fill="#fff"/>', 1); (DOCS/f'{name}.svg').write_text(s, encoding='utf-8'); print(name, w, h)
