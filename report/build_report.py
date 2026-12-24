"""Builds report/report.html from data.json and text.json. Drawings are schematic: no supplied image is used."""
import json, html
from pathlib import Path
R = Path(__file__).parent; D = json.loads((R/'data.json').read_text()); T = json.loads((R/'text.json').read_text(encoding='utf-8'))
ST = ['Not Started', 'Auguring', 'Piling', 'Piling Cap', 'Rafter', 'Bracing', 'Purlin', 'Module Completed']
B, O, INK, MUT, GRID = '#257de0', '#f47230', '#191919', '#5c5c5c', '#e7e7e7'
RAMP = ['#cce3fd', '#b6d5f8', '#9dc8f7', '#84b9f3', '#6aabf1', '#519ced', '#338ced', '#257de0', '#2370cd', '#1b64be', '#1757ac', '#0f4a96', '#0e3d7e']
def t(x, y, s, size=10.5, fill=INK, a='start', w=400): return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{a}" font-weight="{w}">{html.escape(str(s))}</text>'
def svg(w, h, body, label): return f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{html.escape(label)}">{body}</svg>'

def stages():
    out = ''; w = 88
    for k, n in enumerate(ST):
        x = k*w+1; out += f'<rect x="{x}" y="0" width="{w-6}" height="40" rx="3" fill="#e9dfcf"/>'
        xs = [x+11+i*15 for i in range(5)]
        if k == 1: out += ''.join(f'<circle cx="{c}" cy="20" r="3.4" fill="#5b4a35"/>' for c in xs)
        if k in (2, 3): out += ''.join(f'<line x1="{c}" y1="20" x2="{c+5}" y2="11" stroke="#8b7a62" stroke-width="2"/><circle cx="{c}" cy="20" r="{2.2 if k == 2 else 3.6}" fill="{"#4a4a4a" if k == 2 else "#fff"}" stroke="#4a4a4a"/>' for c in xs)
        if k >= 4 and k < 7: out += ''.join(f'<line x1="{c}" y1="7" x2="{c}" y2="33" stroke="#6d7785" stroke-width="2.4"/>' for c in xs)
        if k in (5, 6): out += ''.join(f'<line x1="{c-4}" y1="27" x2="{c+5}" y2="14" stroke="#6d7785" stroke-width="1.3"/>' for c in xs)
        if k == 6: out += ''.join(f'<line x1="{x+4}" y1="{v}" x2="{x+w-10}" y2="{v}" stroke="#fff" stroke-width="2.2"/>' for v in (9, 17, 24, 31))
        if k == 7: out += ''.join(f'<rect x="{x+5+i*12.2}" y="{7+j*13.5}" width="11" height="12.3" fill="#1d3a63"/>' for i in range(6) for j in range(2))
        out += t(x+(w-6)/2, 53, n, 9.6, INK, 'middle')
    return svg(704, 58, out, 'Eight construction stages drawn as simple top views')

def box(x, y, w, h, a, b='', on=False):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{"#e8f1fd" if on else "#fff"}" stroke="{B if on else "#b9b9b9"}"/>'
    return s+t(x+w/2, y+(h/2-3 if b else h/2+4), a, 11, INK, 'middle', 600)+(t(x+w/2, y+h/2+12, b, 9.3, MUT, 'middle') if b else '')
def arrow(p): return f'<path d="{p}" fill="none" stroke="#7a7a7a" stroke-width="1.3" marker-end="url(#a)"/>'

def pipeline():
    s = '<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="#7a7a7a"/></marker></defs>'
    pair = bool(D['pair'])
    s += box(0, 4, 124, 44, 'Current photo', 'one table from above')+arrow('M124 26H152')+box(152, 4, 128, 44, 'Resize, standardise', '64×512 and 96×768')+arrow('M280 26H308')
    s += box(308, 4, 146, 44, 'Fine-tuned CNN', 'ConvNeXt, pretrained', True)+arrow('M454 26H482')+box(482, 4, 104, 44, 'Average', '12 runs × 5 folds', True)
    s += box(0, 70, 124, 44, 'Earlier stage', 'if surveyed before')+arrow('M124 92H152')+box(152, 70, 302, 44, 'How this site usually moves on', 'counts of stage → next stage, by site and time gap', True)
    s += arrow('M534 48V70')+arrow('M454 92H482')+box(482, 70, 104, 44, 'Combine', 'probability × history½', True)+arrow('M586 92H612')+box(612, 70, 92, 44, 'One stage', '+ confidence')
    if pair:
        s += box(0, 136, 124, 44, 'Current + earlier', 'both photos')+arrow('M124 158H152')+box(152, 136, 302, 44, 'Two-photo network', 'shared CNN compares the two photos and earlier stage', True)+arrow('M454 158H658V116')
    return svg(704, 182 if pair else 118, s, 'Pipeline from photo and earlier stage to one predicted stage')

def progress():
    S = D['steps']; h = 25; x0, x1 = 268, 640; lo, hi = .75, .95; X = lambda v: x0+(v-lo)/(hi-lo)*(x1-x0); s = ''
    for v in (.75, .8, .85, .9, .95): s += f'<line x1="{X(v)}" y1="20" x2="{X(v)}" y2="{24+h*len(S)}" stroke="{GRID}"/>'+t(X(v), 36+h*len(S), f'{v:.2f}', 9.3, MUT, 'middle')
    s += f'<rect x="{x0}" y="3" width="9" height="9" rx="4.5" fill="{B}"/>'+t(x0+14, 11, 'Macro F1', 10, MUT)+f'<rect x="{x0+80}" y="3" width="9" height="9" fill="{O}" transform="rotate(45 {x0+84.5} 7.5)"/>'+t(x0+96, 11, 'Accuracy', 10, MUT)
    for i, r in enumerate(S):
        y = 32+h*i; last = i == len(S)-1; a, b = X(r['macro_f1']), X(r['acc'])
        s += t(256, y+4, r['name'], 10.6, INK, 'end', 600 if last else 400)+f'<line x1="{a}" y1="{y}" x2="{b}" y2="{y}" stroke="#c2c2c2" stroke-width="2"/><circle cx="{a}" cy="{y}" r="5" fill="{B}"/><rect x="{b-4.2}" y="{y-4.2}" width="8.4" height="8.4" fill="{O}" transform="rotate(45 {b} {y})"/>'
        s += t(a-9, y+4, f"{r['macro_f1']:.3f}", 9.8, INK, 'end', 600 if last else 400)+t(b+9, y+4, f"{r['acc']:.1%}", 9.8, INK, 'start', 600 if last else 400)
    return svg(704, 44+h*len(S), s, 'Macro F1 and accuracy after each step')

def folds():
    s = ''; import random; rnd = random.Random(4); 
    for k in range(5):
        x = k*64; s += t(x+27, 9, f'Test {k+1}', 9.3, MUT, 'middle')
        for j in range(15): q = (j*7+3) % 5 == k; s += f'<rect x="{x+(j%3)*18}" y="{14+(j//3)*13}" width="16" height="11" rx="2" fill="{O if q else "#cfe2fa"}"/>'
    s += f'<rect x="0" y="86" width="9" height="9" rx="2" fill="#cfe2fa"/>'+t(13, 94, 'train on these regions', 9.3, MUT)+f'<rect x="130" y="86" width="9" height="9" rx="2" fill="{O}"/>'+t(143, 94, 'test on these, never seen', 9.3, MUT)
    return svg(312, 98, s, 'Five tests, each hiding different whole regions')

def heat():
    C = D['cm']; c = 30; x0, y0 = 92, 16; s = t(x0+4*c, 10, 'Model says', 9.6, MUT, 'middle'); ab = ['NS', 'Aug', 'Pil', 'Cap', 'Raf', 'Bra', 'Pur', 'Mod']
    for i in range(8):
        n = sum(C[i]); s += t(x0-6, y0+i*20+14, ST[i], 9.6, INK, 'end')+t(x0+i*c+c/2, y0+8*20+12, ab[i], 9.3, MUT, 'middle')
        for j in range(8):
            v = C[i][j]/n; k = min(12, int(v*12.99)); f = '#f7f7f7' if C[i][j] == 0 else RAMP[k]
            s += f'<rect x="{x0+j*c}" y="{y0+i*20}" width="{c-2}" height="18" rx="2" fill="{f}"/>'+(t(x0+j*c+c/2-1, y0+i*20+13, C[i][j], 9.6, '#fff' if k >= 7 and C[i][j] else INK, 'middle') if C[i][j] else '')
    return svg(334, 194, s, 'Confusion matrix, true stage in rows')

def bars():
    s = ''; x0, w = 100, 190
    for i, v in enumerate(D['f1']):
        y = 6+i*21; low = v < .8; s += t(x0-6, y+11, ST[i], 9.6, INK, 'end')+f'<path d="M{x0} {y}h{v*w-4}a4 4 0 0 1 4 4v6a4 4 0 0 1 -4 4h-{v*w-4}z" fill="{O if low else B}"/>'+t(x0+v*w+6, y+11, f'{v:.2f}', 9.8, INK, 'start', 600 if low else 400)
    s += f'<line x1="{x0}" y1="2" x2="{x0}" y2="174" stroke="#c2c2c2"/>'
    return svg(334, 180, s, 'F1 for each stage')

def triage():
    P = D['triage']; X = lambda v: 40+v/.4*270; Y = lambda v: 130-(v-.88)/.12*112; s = ''
    for v in (.88, .92, .96, 1.): s += f'<line x1="40" y1="{Y(v)}" x2="310" y2="{Y(v)}" stroke="{GRID}"/>'+t(34, Y(v)+3, f'{v:.0%}', 9.3, MUT, 'end')
    for v in (0, .1, .2, .3, .4): s += t(X(v), 144, f'{v:.0%}', 9.3, MUT, 'middle')
    s += t(175, 158, 'Share of tables a person checks (least certain first)', 9.6, MUT, 'middle')+'<path d="M'+'L'.join(f"{X(p['check']):.1f} {Y(p['acc']):.1f}" for p in P)+f'" fill="none" stroke="{B}" stroke-width="2.2" stroke-linejoin="round"/>'
    z, k = P[0], next(p for p in P if p['check'] == .2)
    s += f'<circle cx="{X(0)}" cy="{Y(z["acc"])}" r="4.5" fill="{B}"/>'+t(X(0)+9, Y(z['acc'])+11, f"{z['acc']:.1%}", 10, INK, 'start', 600)+f'<circle cx="{X(.2)}" cy="{Y(k["acc"])}" r="4.5" fill="{B}"/>'+t(X(.2)+8, Y(k['acc'])+17, f"{k['acc']:.1%}, {k['caught']:.0%} of errors caught", 10, INK, 'start', 600)
    return svg(334, 162, s, 'Accuracy on the remaining tables as more are checked by a person')

F = D['steps'][-1]; k20 = next(p for p in D['triage'] if p['check'] == .2)
tiles = [(f"{F['acc']:.1%}", 'accuracy on unseen regions'), (f"{F['macro_f1']:.3f}", 'macro F1, all stages equal'), (f"{D['steps'][0]['acc']:.1%}", 'first simple model'), (f"{k20['acc']:.1%}", 'if people check the least certain 20%')]
rows = ''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in T['experiments'])
vid = f'<a href="{T["video"]}">Watch the {T["video_len"]} video summary</a>' if T.get('video') else ''
css = '''@page{size:A4;margin:11mm 12mm}*{box-sizing:border-box}body{font:10.6px/1.45 "Segoe UI",system-ui,sans-serif;color:#191919;margin:0;-webkit-print-color-adjust:exact}
h1{font-size:21px;margin:0;font-weight:600}h2{font-size:12.6px;margin:9px 0 3px;font-weight:600}p{margin:0 0 4px}.sub{color:#5c5c5c;margin:1px 0 7px}a{color:#1757ac}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:0 0 7px}.tile{border:1px solid #dcdcdc;border-radius:5px;padding:5px 9px}.tile b{font-size:18px;font-weight:600;display:block;line-height:1.2}.tile span{color:#5c5c5c;font-size:9.6px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:18px}.cap{color:#5c5c5c;font-size:9.4px;margin:1px 0 4px}table{border-collapse:collapse;width:100%;font-size:9.8px}th{text-align:left;font-weight:600;border-bottom:1.2px solid #8a8a8a;padding:2px 8px 2px 0}td{border-bottom:1px solid #e4e4e4;padding:2.6px 8px 2.6px 0;vertical-align:top}
ul{margin:0;padding-left:14px}li{margin-bottom:2px}.break{break-before:page}mark{background:#ffe9a8}'''
H = f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>{T["title"]}</title><style>{css}</style><body>
<h1>{T["title"]}</h1><p class="sub">C S Deepak · Skylark Drones AI/ML Intern Assignment · 24 December 2026{" · "+vid if vid else ""}</p>
<div class="tiles">{"".join(f'<div class="tile"><b>{a}</b><span>{b}</span></div>' for a, b in tiles)}</div>
<h2>The task: name the highest stage finished across the whole table</h2>{stages()}<p class="cap">Simplified drawings, not supplied images.</p>
<h2>How a photo becomes a stage</h2>{pipeline()}<p>{T["pipeline"]}</p>
<div class="two"><div><h2>What the data told me</h2><ul>{"".join(f"<li>{x}</li>" for x in T["data"])}</ul></div><div><h2>A fair test: hide whole regions</h2>{folds()}<p>{T["split"]}</p></div></div>
<h2>What moved the score</h2>{progress()}<p>{T["progress"]}</p>
<h2 class="break">Experiments, including the ones that did not work</h2><table><tr><th>Question</th><th>What I compared</th><th>Result (accuracy)</th><th>What I took from it</th></tr>{rows}</table><p class="cap">{T["ci"]}</p>
<div class="two"><div><h2>Where it goes wrong</h2>{heat()}<p class="cap">Rows are true stages, columns are predictions, darker is a larger share of the row.</p></div><div><h2>F1 by stage</h2>{bars()}<p class="cap">Orange marks the two weakest stages.</p></div></div>
<p>{T["errors"]}</p>
<div class="two"><div><h2>Using it on a real site</h2>{triage()}</div><div><h2>What this means for a survey team</h2><p>{T["use"]}</p><h2>With more time</h2><ul>{"".join(f"<li>{x}</li>" for x in T["next"])}</ul></div></div>
<h2>Limits and how I used AI</h2><p>{T["limits"]}</p><p>{T["ai"]}</p></body></html>'''
(R/'report.html').write_text(H, encoding='utf-8'); print('ok', len(H))
