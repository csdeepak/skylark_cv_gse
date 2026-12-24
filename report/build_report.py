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

def strip(x, y, w, h):
    xs = [x+w*(i+.5)/9 for i in range(9)]
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#e6d9c3"/>'+''.join(f'<path d="M{c:.1f} {y+3}V{y+h-3}" stroke="#6d7785" stroke-width="2"/><path d="M{c-3:.1f} {y+h-6}L{c+4:.1f} {y+6}" stroke="#48525f" stroke-width="1.1"/>' for c in xs)

def pipeline():
    s = '<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="#7a7a7a"/></marker></defs>'
    s += t(66, 10, 'Photo of one table', 10.4, INK, 'middle', 600)+strip(2, 36, 128, 24)+t(66, 90, '96 × 768 example', 9.2, MUT, 'middle')+arrow('M134 48H154')
    s += t(306, 10, 'Fine-tuned ConvNeXt', 10.4, INK, 'middle', 600)+f'<rect x="158" y="17" width="296" height="62" rx="6" fill="#f1f7fe" stroke="{B}"/>'
    for x, w, h, n, lab in ((168, 84, 21, 5, '24×192'), (276, 58, 15, 6, '12×96'), (358, 38, 10, 7, '6×48'), (418, 22, 6, 8, '3×24')):
        s += ''.join(f'<rect x="{x+i*1.6}" y="{52-h/2-i*2.2+3:.1f}" width="{w-10}" height="{h}" rx="1.5" fill="{RAMP[3+n-5]}" stroke="#fff" stroke-width=".6"/>' for i in range(n))+t(x+w/2-3, 75, lab, 8.8, MUT, 'middle')
    s += t(306, 90, 'four steps: from fine detail to the pattern of the whole table', 9.2, MUT, 'middle')+arrow('M456 48H476')
    s += t(528, 10, '8 stage scores', 10.4, INK, 'middle', 600)+''.join(f'<rect x="{484+i*11}" y="{74-h}" width="8" height="{h}" rx="1.5" fill="{B if h == 46 else "#9dc8f7"}"/>' for i, h in enumerate((3, 3, 4, 9, 34, 46, 7, 3)))+t(528, 90, 'illustration', 9.2, MUT, 'middle')+arrow('M578 48H600')
    s += box(602, 26, 100, 44, 'Mean per stage', '12 runs', True)+arrow('M652 70V112')
    s += box(0, 114, 130, 42, 'Earlier survey', 'stage and time since')+arrow('M130 135H156')+box(158, 114, 296, 42, 'How tables at this site usually move on', 'learned from development tables only', True)+arrow('M454 135H476')
    s += box(478, 114, 224, 42, 'Adjust the scores, take the highest', 'no earlier label: photo only (107 targets)', True)
    return svg(704, 160, s, 'A photo passes through a fine-tuned network to eight scores, which are averaged and adjusted by the earlier survey')

def progress():
    S = [D['steps'][i] for i in (0, 1, 3, 4, 5, 6)]; N = ['One network + simple classifier', 'Two networks averaged', '+ site history', 'One network', '12 runs averaged', '+ site history (final model)']; h = 19; s = ''; Y = lambda i: 30+h*i+(12 if i > 2 else 0)
    for key, name, x0, lo, hi, f in (('acc', 'Accuracy', 262, .78, .92, '{:.1%}'), ('macro_f1', 'Macro F1', 500, .75, .89, '{:.3f}')):
        X = lambda v: x0+(v-lo)/(hi-lo)*170; s += t(x0, 11, name, 10.4, INK, 'start', 600)+t(x0, Y(5)+17, f.format(lo), 9, MUT)+t(x0+170, Y(5)+17, f.format(hi), 9, MUT, 'end')
        for i, r in enumerate(S):
            y, v = Y(i), r[key]; last = i == 5; s += f'<line x1="{x0}" y1="{y}" x2="{x0+170}" y2="{y}" stroke="{GRID}"/><circle cx="{X(v):.1f}" cy="{y}" r="{5.5 if last else 4.5}" fill="{B if last else "#6aabf1"}"/>'+t(X(v)+10, y+3.6, f.format(v), 10, INK, 'start', 600 if last else 400)
        for q in ((0, 1, 2), (3, 4, 5)): s += '<path d="M'+'L'.join(f'{X(S[i][key]):.1f} {Y(i)}' for i in q)+'" fill="none" stroke="#6aabf1" stroke-width="1.6" opacity=".55"/>'
    for i, n in enumerate(N): s += t(246, Y(i)+4, n, 10.2, INK, 'end', 600 if i == 5 else 400)
    s += t(0, Y(1)+4, 'Frozen', 10.2, MUT)+t(0, Y(4)+4, 'Fine-tuned', 10.2, MUT)+f'<path d="M62 {Y(0)-6}V{Y(2)+6}M62 {Y(3)-6}V{Y(5)+6}" stroke="#c2c2c2" stroke-width="1.5"/>'
    return svg(704, Y(5)+20, s, 'Accuracy and macro F1 for frozen and fine-tuned models, before and after blending and site history')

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
    s += t(x0+8*c+16, 10, 'F1', 9.6, MUT, 'middle')+''.join(t(x0+8*c+16, y0+i*20+13, f'{v:.2f}', 9.8, INK, 'middle', 600 if v < .8 else 400) for i, v in enumerate(2*C[i][i]/(sum(C[i])+sum(q[i] for q in C)) for i in range(8)))
    return svg(366, 194, s, 'Confusion matrix, true stage in rows, with F1 for each stage')

def moves():
    C = D['moves']; c, r = 30, 13.6; x0, y0 = 92, 14; s = t(x0+4*c, 9, 'Stage at this survey', 9.3, MUT, 'middle'); ab = ['NS', 'Aug', 'Pil', 'Cap', 'Raf', 'Bra', 'Pur', 'Mod']
    for i in range(8):
        n = max(1, sum(C[i])); s += t(x0-6, y0+i*r+10, ST[i], 9.3, INK, 'end')+t(x0+i*c+c/2, y0+8*r+10, ab[i], 9.3, MUT, 'middle')
        for j in range(8):
            v = C[i][j]; k = min(12, int(v/n*12.99)); s += f'<rect x="{x0+j*c}" y="{y0+i*r}" width="{c-2}" height="{r-2}" rx="2" fill="{RAMP[k] if v else "#f7f7f7"}"/>'+(t(x0+j*c+c/2-1, y0+i*r+9.4, v, 9, '#fff' if k >= 7 else INK, 'middle') if v else '')
    return svg(334, 136, s, 'How tables moved from their previous stage, in rows, to their stage at this survey')

def sites():
    n = sum(D['targets'].values()); o = sorted(D['site'], key=lambda k: D['site'][k][0]); s = t(92, 9, 'Accuracy', 9.3, MUT)+t(334, 9, 'Share of targets', 9.3, MUT, 'end'); w = 135
    for i, k in enumerate(o):
        a, y = D['site'][k][0], 17+i*22; s += t(86, y+11, 'Site '+k[2:], 9.6, INK, 'end')+f'<path d="M92 {y}h{a*w-4}a4 4 0 0 1 4 4v6a4 4 0 0 1 -4 4h-{a*w-4}z" fill="{B}"/>'+t(98+a*w, y+11, f'{a:.1%}', 9.8)+t(334, y+11, f"{D['targets'][k]/n:.0%}", 9.8, INK, 'end')
    return svg(334, 106, s, 'Accuracy at each site and its share of the evaluation targets')

def closeup():
    def cell(x, brace):
        q = f'<rect x="{x}" y="14" width="152" height="70" rx="4" fill="#e6d9c3"/>'
        for c in (x+38, x+114): q += f'<path d="M{c} 20V78" stroke="#6d7785" stroke-width="6"/>'+(f'<path d="M{c-20} 68L{c+22} 30" stroke="{O}" stroke-width="3"/>' if brace else '')
        return q
    C = D['cm']; r, q = C[4][5], C[5][4]; s = cell(0, False)+cell(182, True)+t(76, 9, 'Rafter', 10.2, INK, 'middle', 600)+t(258, 9, 'Bracing', 10.2, INK, 'middle', 600)
    s += '<defs><marker id="c" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="#7a7a7a"/></marker></defs><path d="M76 104H252" stroke="#7a7a7a" stroke-width="1.3" marker-end="url(#c)"/><path d="M258 129H82" stroke="#7a7a7a" stroke-width="1.3" marker-end="url(#c)"/>'
    s += t(167, 98, f'{r} of {sum(C[4])} Rafter photos called Bracing', 9.8, INK, 'middle')+t(167, 123, f'{q} of {sum(C[5])} Bracing photos called Rafter', 9.8, INK, 'middle')
    return svg(334, 136, s, 'Rafter and Bracing differ only by thin diagonal braces')

def review():
    n = sum(map(sum, D['cm'])); e = D['errors']; k = next(p for p in D['triage'] if p['check'] == .2); m = int(.2*n); c = round(k['caught']*e); r = e-c; w = 700/n; x = m*w; s = ''
    for x0, tot, bad, a, b, on in ((0, m, c, f'Flag {m:,} for review', f'{c} model errors', True), (x+3, n-m, r, f'Accept {n-m:,} automatically', f'{r} model errors · {k["acc"]:.1%} correct', False)):
        s += f'<rect x="{x0}" y="16" width="{tot*w-3:.1f}" height="22" rx="3" fill="#cfe2fa"/><rect x="{x0}" y="16" width="{bad*w:.1f}" height="22" rx="3" fill="{O}"/>'+t(x0, 10, a, 10.2, INK, 'start', 600)+t(x0, 51, b, 9.8)
    s += f'<rect x="560" y="43" width="9" height="9" fill="{O}"/>'+t(573, 51, 'model wrong', 9.3, MUT)+'<rect x="636" y="43" width="9" height="9" fill="#cfe2fa"/>'+t(649, 51, 'correct', 9.3, MUT)
    return svg(704, 56, s, 'Sending the least certain fifth to a person catches most errors')

F = D['steps'][-1]; G = (F['acc']-D['steps'][3]['acc'])*100
tiles = [(f"{F['acc']:.1%}", 'accuracy on held-out regions (5 folds)'), (f"{F['macro_f1']:.3f}", 'macro F1, every stage counts equally'), (f'+{G:.1f} points', 'over frozen networks with site history (84.2%)')]
rows = ''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in T['experiments'])
links = f'<a href="{T["repo"]}">Code on GitHub</a>'
corner = f'<a class="corner" href="{T["video"]}">▶ Demo video ({T["video_len"]})</a>' if T.get('video') else ''
css = '''@page{size:A4;margin:9mm 12mm}*{box-sizing:border-box}body{font:10.6px/1.45 "Segoe UI",system-ui,sans-serif;color:#191919;margin:0;-webkit-print-color-adjust:exact}
h1{font-size:21px;margin:0;font-weight:600}h2{font-size:12.6px;margin:7px 0 2px;font-weight:600}p{margin:0 0 4px}.sub{color:#5c5c5c;margin:1px 0 7px}a{color:#1757ac}
.links{margin:-4px 0 7px;font-size:11px}.corner{position:absolute;top:2px;right:0;background:#1b64be;color:#fff;text-decoration:none;font-size:11.5px;font-weight:600;padding:6px 12px;border-radius:5px}body{position:relative}.tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0 0 7px}.tile{border:1px solid #dcdcdc;border-radius:5px;padding:5px 9px}.tile b{font-size:18px;font-weight:600;display:block;line-height:1.2}.tile span{color:#5c5c5c;font-size:9.6px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:18px}.cap{color:#5c5c5c;font-size:9.4px;margin:1px 0 4px}table{border-collapse:collapse;width:100%;font-size:9.8px}th{text-align:left;font-weight:600;border-bottom:1.2px solid #8a8a8a;padding:2px 8px 2px 0}td{border-bottom:1px solid #e4e4e4;padding:2.6px 8px 2.6px 0;vertical-align:top}
.n td:nth-child(2),.n td:nth-child(3){font-variant-numeric:tabular-nums}ul{margin:0;padding-left:14px}li{margin-bottom:2px}.break{break-before:page}mark{background:#ffe9a8}'''
own = '<h2>What I saw and decided</h2>'+''.join(f'<p>{x}</p>' for x in T['own']) if T.get('own') else ''
H = f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>{T["title"]}</title><style>{css}</style><body>{corner}
<h1>{T["title"]}</h1><p class="sub">C S Deepak · Skylark Drones AI/ML Intern Assignment · 24 December 2026 &nbsp;|&nbsp; {links}</p>
<div class="tiles">{"".join(f'<div class="tile"><b>{a}</b><span>{b}</span></div>' for a, b in tiles)}</div>
<h2>The task: name the highest stage finished across the whole table <span class="cap">(simplified drawings)</span></h2>{stages()}
<h2>How a photo becomes a stage</h2>{pipeline()}<p>{T["pipeline"]}</p><p class="cap">{T["pipe_note"]}</p>
<div class="two"><div><h2>What the data told me</h2><ul>{"".join(f"<li>{x}</li>" for x in T["data"])}</ul></div><div><h2>A fair test: hide whole regions</h2>{folds()}<p>{T["split"]}</p></div></div>
<h2>What moved the score</h2>{progress()}<p>{T["progress"]}</p>
<div class="two"><div><h2>How tables move between surveys</h2>{moves()}<p class="cap">{T["moves"]}</p></div><div><h2>Not every site is equally hard</h2>{sites()}<p>{T["sites"]}</p></div></div>
<h2 class="break">Second idea, tested and dropped: show the network the earlier photo too</h2>
<table class="n"><tr><th>Model</th><th>Accuracy</th><th>Macro F1</th><th>Decision</th></tr>{"".join("<tr>"+"".join(f"<td>{c}</td>" for c in r)+"</tr>" for r in T["round2"])}</table><p class="cap">{T["round2_note"]}</p>
<h2>Smaller experiments</h2><table><tr><th>Question</th><th>What I compared</th><th style="width:19%">Accuracy</th><th>What it showed</th></tr>{rows}</table><p class="cap">{T["ci"]}</p>
<div class="two"><div><h2>Where it goes wrong</h2>{heat()}<p class="cap">Rows are true stages, columns are predictions.</p></div><div><h2>The hardest pair: is there a thin diagonal brace?</h2>{closeup()}<p>{T["errors"]}</p></div></div>
<h2>Using it on site: a simulated review of 2,395 held-out photos</h2>{review()}<p>{T["use"]}</p>
<div class="two"><div><h2>With more time</h2><ul>{"".join(f"<li>{x}</li>" for x in T["next"])}</ul></div><div><h2>Limits</h2><p>{T["limits"]}</p></div></div>
{own}<h2>How I used AI</h2><p>{T["ai"]}</p></body></html>'''
(R/'report.html').write_text(H, encoding='utf-8'); print('ok', len(H))
