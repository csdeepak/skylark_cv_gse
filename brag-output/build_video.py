"""Narrated project video: writes composition/index.html. Scene lengths follow the voice files; numbers come from report/data.json and
outputs/run_*.json. Every drawing is schematic; no supplied image is used."""
import json, random, wave
from pathlib import Path
R = Path(__file__).parent; P = R.parent; D = json.loads((P/'report/data.json').read_text()); S = D['steps']; k = next(p for p in D['triage'] if p['check'] == .2); C = D['cm']
N = json.loads((R/'narration.json').read_text(encoding='utf-8')); pc = lambda v: f'{v:.1%}'
FINAL = ['nano_none', 'nano_dim', 'nano_none_hi', 'nano_dim_hi', 'nano_none_s1', 'nano_dim_s1', 'nano_none_long', 'small_none_hi', 'small_dim_hi', 'small_none', 'small_none_s1', 'small_none_hi_s1']
run = lambda n: json.loads((P/f'outputs/run_{n}.json').read_text())['acc']
def dur(n):
    with wave.open(str(R/f'voice/{n}.wav')) as w: return w.getnframes()/w.getframerate()
t0, at, ln, js, T = 0, {}, {}, [], 0
for n in N: at[n] = round(T, 2); ln[n] = round(dur(n)+(1.0 if n != 'end' else 2.6), 2); T = round(T+ln[n], 2)
def when(n, phrase):  # time at which a phrase is spoken, by its position in the text
    i = N[n].index(phrase); return round(at[n]+.35+dur(n)*i/len(N[n]), 2)
up = lambda s, t, d=.5: js.append(f'up("{s}",{t:.2f},{d});')
grow = lambda s, t, ax='X', o='left': js.append(f'tl.fromTo("{s}",{{scale{ax}:0}},{{scale{ax}:1,transformOrigin:"{o}",duration:.6,ease:"power3.out"}},{t:.2f});')
xs = [90+i*136 for i in range(10)]
def layer(i):
    m = lambda f: ''.join(f(x) for x in xs)
    return ['', m(lambda x: f'<circle cx="{x}" cy="160" r="21" fill="#5b4a35"/>'), m(lambda x: f'<path d="M{x} 160l34 -52" stroke="#8b7a62" stroke-width="11"/><circle cx="{x}" cy="160" r="12" fill="#3c3c3c"/>'),
            m(lambda x: f'<circle cx="{x}" cy="160" r="19" fill="#fff" stroke="#4a4a4a" stroke-width="5"/>'), m(lambda x: f'<path d="M{x} 34V286" stroke="#6d7785" stroke-width="15"/>'),
            m(lambda x: f'<path d="M{x-34} 226L{x+38} 92" stroke="#48525f" stroke-width="7"/>'), ''.join(f'<path d="M30 {y}H1374" stroke="#fdfdfd" stroke-width="13"/>' for y in (58, 126, 194, 262)),
            ''.join(f'<rect x="{30+i*84.2}" y="{36+j*126}" width="80" height="120" fill="#1d3a63"/>' for i in range(16) for j in range(2))][i]
def table(n, tag=None): return '<svg viewBox="0 0 1404 320" width="100%"><rect width="1404" height="320" rx="14" fill="#e6d9c3"/>'+''.join(f'<g id="{tag}{i}">{layer(i)}</g>' if tag else layer(i) for i in range(1, n+1))+'</svg>'
ST = ['Not Started', 'Auguring', 'Piling', 'Piling Cap', 'Rafter', 'Bracing', 'Purlin', 'Module Completed']; body = {}
# intro
body['intro'] = f'<h1 id="i1">How far has this solar table been built?</h1><div class="tab" id="i2">{table(7, "s")}</div><div class="labels">{"".join(f"<span id=l{i}>{n}</span>" for i, n in enumerate(ST))}</div>'
up('#i1', .05); up('#i2', .25); g = (ln['intro']-2.2)/7
for i in range(8):
    q = .7+i*g; js.append(f'lit({i},{q:.2f},{g:.2f});')
    if i: js.append(f'tl.fromTo("#s{i}",{{opacity:0,y:-16}},{{opacity:1,y:0,duration:.25,ease:"power2.out"}},{q:.2f});')
# data
cells = [('2,395', 'labelled photos', '2,395'), ('845', 'tables', '845'), ('4', 'sites', 'across four')]
body['data'] = '<em>The data</em><h1 id="d0">The same tables, seen again and again</h1><div class="nums">'+''.join(f'<div id="d{i+1}"><b>{a}</b><span>{b}</span></div>' for i, (a, b, _) in enumerate(cells))+'</div><div class="visits">'+''.join(f'<div id="v{i}"><p>{a}</p>{table(m)}<strong>{b}</strong></div>' for i, (a, m, b) in enumerate((('Survey 1', 2, 'Piling'), ('Survey 2', 4, 'Rafter'), ('Survey 3', 0, '?'))))+'</div><p class="note">Illustration of one table over time</p>'
up('#d0', at['data']+.1); [up(f'#d{i+1}', when('data', c[2])) for i, c in enumerate(cells)]; [up(f'#v{i}', when('data', 'Many tables')+i*.9) for i in range(3)]
# split
rnd = random.Random(5); fold = [i % 5 for i in range(70)]; rnd.shuffle(fold)
body['split'] = '<em>Decision 1</em><h1 id="p0">Hide whole regions, then test on them</h1><div class="map">'+''.join(f'<i class="rg f{f}"></i>' for f in fold)+'</div><div class="key"><span><i style="background:#9dc8f7"></i>train</span><span><i style="background:#f47230"></i>test, never seen</span></div>'
up('#p0', at['split']+.1); up('.map', at['split']+.5); up('.key', at['split']+.9); a = when('split', 'so we hid'); g = (at['split']+ln['split']-.6-a)/5
for f in range(5): js.append(f'tl.to(".f{f}",{{backgroundColor:"#f47230",duration:.25}},{a+f*g:.2f});'+(f'tl.to(".f{f}",{{backgroundColor:"#9dc8f7",duration:.25}},{a+(f+1)*g:.2f});' if f < 4 else ''))
# phase 1
body['phase1'] = f'<em>Phase 1</em><h1 id="a0">Start simple, then add the last survey</h1><div class="line"><div class="card" id="a1"><p>Photo</p>{table(5)}</div><div class="net" id="a2">2 ready-made<br>networks</div><div class="big" id="a3"><b>{pc(S[1]["acc"])}</b><span>photo only</span></div></div><div class="line two"><div class="card" id="a4"><p>Last survey, same site</p><strong>Rafter</strong></div><div class="net alt" id="a5">How tables here<br>usually move on</div><div class="big" id="a6"><b>{pc(S[3]["acc"])}</b><span>photo + history</span></div></div>'
up('#a0', at['phase1']+.1); up('#a1', at['phase1']+.8); up('#a2', when('phase1', 'Two ready')); up('#a3', when('phase1', 'reached 82')); up('#a4', when('phase1', 'Then we added')); up('#a5', when('phase1', 'Tables move')); up('#a6', when('phase1', 'That brought'))
# phase 2
maps = ''.join(f'<g id="m{j}">'+''.join(f'<rect x="{x+i*7}" y="{180-h/2-i*9:.0f}" width="{w}" height="{h}" rx="5" fill="{c}" stroke="#fff" stroke-width="2.5"/>' for i in range(n))+'</g>' for j, (x, w, h, n, c) in enumerate(((330, 330, 84, 5, '#9dc8f7'), (760, 220, 58, 6, '#6aabf1'), (1080, 130, 38, 7, '#338ced'), (1310, 62, 24, 8, '#1b64be'))))
bar = lambda i, v, n, c: f'<div class="hb"><span>{n}</span><div><i id="b{i}" style="width:{v*1050:.0f}px;background:{c}"></i></div><b id="n{i}">{pc(v)}</b></div>'
body['phase2'] = f'<em>Phase 2</em><h1 id="b00">Retrain the network on solar tables</h1><svg viewBox="0 0 1660 260" width="1660"><g id="m9"><rect x="0" y="150" width="250" height="60" rx="6" fill="#e6d9c3"/>'+''.join(f'<path d="M{18+i*24} 156V204" stroke="#6d7785" stroke-width="5"/>' for i in range(10))+f'</g>{maps}<g id="m8">'+''.join(f'<rect x="{1450+i*24}" y="{215-h}" width="18" height="{h}" rx="3" fill="{"#1b64be" if h > 120 else "#9dc8f7"}"/>' for i, h in enumerate((8, 8, 12, 26, 84, 130, 18, 8)))+f'</g></svg>{bar(1, S[0]["acc"], "Ready-made", "#9dc8f7")}{bar(2, S[4]["acc"], "Retrained", "#1b64be")}<p class="note">Same network, tested on hidden regions</p>'
a = at['phase2']; up('#b00', a+.1); [up(f'#m{j}', a+.7+i*.45) for i, j in enumerate((9, 0, 1, 2, 3, 8))]
q = when('phase2', 'from 81'); grow('#b1', q-.3); up('#n1', q); grow('#b2', q+1.1); up('#n2', q+1.4)
# blend
X = lambda v: 60+(v-.87)/(.91-.87)*1540; acc = [run(n) for n in FINAL]; dots = ''; used = []
for i, v in enumerate(sorted(acc)):
    lv = 0
    while any(abs(X(v)-x) < 40 and l == lv for x, l in used): lv += 1
    used.append((X(v), lv)); dots += f'<circle class="rd" cx="{X(v):.0f}" cy="{270-lv*44}" r="17" fill="#6aabf1"/>'
ax = ''.join(f'<text x="{X(v)}" y="352" font-size="30" fill="#5c5c5c" text-anchor="middle">{v:.0%}</text><path d="M{X(v)} 300v14" stroke="#8a8a8a" stroke-width="2"/>' for v in (.87, .88, .89, .90, .91))
body['blend'] = f'<em>Decision 2</em><h1 id="e0">Average twelve runs, not one lucky run</h1><svg viewBox="0 0 1660 370" width="1660" style="margin-top:50px"><path d="M60 300H1600" stroke="#8a8a8a" stroke-width="2"/>{ax}{dots}<g id="e5"><path d="M{X(S[5]["acc"]):.0f} 60V300" stroke="#1b64be" stroke-width="5"/><text x="{X(S[5]["acc"])-16:.0f}" y="88" font-size="34" fill="#191919" text-anchor="end">average {pc(S[5]["acc"])}</text></g><g id="e6"><path d="M{X(S[6]["acc"]):.0f} 60V300" stroke="#f47230" stroke-width="5"/><text x="{X(S[6]["acc"])+16:.0f}" y="88" font-size="34" fill="#191919">+ history</text></g></svg><div class="big left" id="e7"><b>{pc(S[6]["acc"])}</b><span>on regions it never saw</span></div><p class="note">Each dot is one training run, photo only</p>'
a = at['blend']; up('#e0', a+.1); js.append(f'tl.fromTo(".rd",{{opacity:0,y:-60}},{{opacity:1,y:0,duration:.4,stagger:.22,ease:"power2.out"}},{a+.8:.2f});'); up('#e5', when('blend', 'we averaged')); up('#e6', when('blend', 'With site')); up('#e7', when('blend', '90.4'))
# failed
body['failed'] = f'<em>What did not work</em><h1 id="f0">Two ideas that did not help</h1><div class="cards"><div class="card" id="f1"><p>Dim the neighbouring tables</p><svg viewBox="0 0 600 190"><rect width="600" height="190" rx="8" fill="#b9ae9b"/><rect y="62" width="600" height="66" fill="#e6d9c3"/>'+''.join(f'<path d="M{40+i*58} 68V122" stroke="#6d7785" stroke-width="8"/><path d="M{40+i*58} 8V54M{40+i*58} 136V182" stroke="#8d8a86" stroke-width="8"/>' for i in range(10))+f'</svg><b>−0.3 points</b><span>no clear gain</span></div><div class="card" id="f2"><p>A different network</p><div class="duel"><div><strong>ConvNeXt-Nano</strong><b>{pc(run("nano_none"))}</b></div><div><strong>EfficientNetV2-S</strong><b>{pc(run("effv2s_none"))}</b></div></div><span>worse, one setting tried</span></div></div>'
a = at['failed']; up('#f0', a+.1); up('#f1', when('failed', 'Dimming')); up('#f2', when('failed', 'A different'))
# phase 3
body['phase3'] = f'<em>Phase 3</em><h1 id="g0">Show it the earlier photo too</h1><div class="line tight"><div class="pairs" id="g1"><div class="card"><p>Earlier photo</p>{table(3)}</div><div class="card"><p>Photo today</p>{table(5)}</div></div><div class="net" id="g2">Two-photo<br>network</div><table id="g3"><tr><th></th><th>Accuracy</th><th>Macro F1</th></tr><tr><td>Our model</td><td><b>90.4%</b></td><td><b>0.881</b></td></tr><tr><td>Mixed with two-photo</td><td>90.3%</td><td>0.879</td></tr></table></div><div class="rule" id="g4">Rule set first: switch only if both scores rise</div><div class="verdict" id="g5">Neither rose. Keep the simpler model.</div>'
a = at['phase3']; up('#g0', a+.1); up('#g1', a+.7); up('#g2', a+1.6); up('#g4', when('phase3', 'We set the rule')); up('#g3', when('phase3', 'They did not')-.4); up('#g5', when('phase3', 'So we kept'))
# errors
def cell(b): return '<svg viewBox="0 0 600 300"><rect width="600" height="300" rx="12" fill="#e6d9c3"/>'+''.join(f'<path d="M{c} 24V276" stroke="#6d7785" stroke-width="22"/>'+(f'<path class="brace" d="M{c-70} 236L{c+76} 90" stroke="#f47230" stroke-width="11"/>' if b else '') for c in (110, 300, 490))+'</svg>'
adj = sum(C[i][j] for i in range(8) for j in range(8) if abs(i-j) == 1)
body['errors'] = f'<em>Where it goes wrong</em><h1 id="h0">{adj} of {D["errors"]} mistakes are one stage off</h1><div class="cards"><div id="h1">{cell(0)}<h2>Rafter</h2><p>{C[4][5]} of {sum(C[4])} called Bracing</p></div><div id="h2">{cell(1)}<h2>Bracing</h2><p>{C[5][4]} of {sum(C[5])} called Rafter</p></div></div>'
a = at['errors']; up('#h0', a+.1); q = when('errors', 'The hardest'); up('#h1', q); up('#h2', q+.5); js.append(f'tl.fromTo(".brace",{{opacity:0}},{{opacity:1,duration:.4,stagger:.2}},{when("errors", "the difference"):.2f});')
# use
U = set(random.Random(3).sample(range(100), 20))
body['use'] = f'<em>Using it on site</em><h1 id="u0">It knows when it is unsure</h1><div class="use"><div class="dots">{"".join(f"<i class={chr(34)}dot{" un" if n in U else ""}{chr(34)}></i>" for n in range(100))}</div><div class="say"><p id="u1">A person checks the<br>least certain 20%</p><b id="u2">{pc(k["acc"])}</b><p id="u3">correct on the rest</p></div></div><p class="note">Simulated on 2,395 development photos</p>'
a = at['use']; up('#u0', a+.1); up('.dots', a+.6); q = when('use', 'Send the'); js.append(f'tl.to(".un",{{backgroundColor:"#f47230",duration:.3,stagger:.05}},{q:.2f});'); up('#u1', q); up('#u2', when('use', '96.7')); up('#u3', when('use', '96.7')+.3)
# end
L = [('Test fairly before you trust a score', 'Test fairly'), ('Teach the model your problem', 'Teach the model'), ('Keep only what the evidence supports', 'Keep only'), ('Let people handle the hard cases', 'And let people')]
body['end'] = '<em>What this project taught us</em><ol>'+''.join(f'<li id="z{i}"><b>{i+1}</b>{a}</li>' for i, (a, _) in enumerate(L))+f'</ol><div class="close" id="z8"><div><b>{pc(S[6]["acc"])}</b><span>accuracy on hidden regions</span></div><div><strong>From drone photo to progress<br>a site team can act on</strong><p>C S Deepak · Skylark Drones AI/ML assignment</p></div></div><p class="note" id="z9">Drawings are illustrations. Narrated by an AI voice.</p>'
[up(f'#z{i}', when('end', b)) for i, (_, b) in enumerate(L)]; up('#z8', when('end', 'That is how')); up('#z9', when('end', 'That is how')+.6)

sc = ''.join(f'<section id="sc-{n}" class="scene clip" data-start="{at[n]}" data-duration="{ln[n]}" data-track-index="1">{body[n]}</section>' for n in N)
aud = f'<audio id="bed" src="assets/music/bed.mp3" data-start="0" data-duration="{T}" data-track-index="10" data-volume="0.07"></audio>'+''.join(f'<audio id="vo-{n}" src="assets/voice/{n}.wav" data-start="{at[n]+.35:.2f}" data-duration="{dur(n):.2f}" data-track-index="11" data-volume="1"></audio>' for n in N)
css = '''*{margin:0;padding:0;box-sizing:border-box}html,body{width:1920px;height:1080px;overflow:hidden;background:#fbfbfa}#root{position:relative;width:1920px;height:1080px;background:#fbfbfa;color:#191919;font-family:"Segoe UI",sans-serif}
.scene{position:absolute;inset:0;padding:84px 130px}em{display:block;font-style:normal;font-size:34px;font-weight:600;color:#1b64be;margin-bottom:10px}h1{font-size:74px;line-height:1.16;font-weight:600;letter-spacing:-1.5px}h2{font-size:46px;font-weight:600;margin-top:22px}.note{position:absolute;left:130px;bottom:50px;font-size:27px;color:#5c5c5c}
.tab{margin-top:80px}.labels{display:grid;grid-template-columns:repeat(7,1fr) 1.45fr;margin-top:54px;text-align:center;font-size:29px}.labels span{color:#5c5c5c;padding:12px 0;border-radius:10px;white-space:nowrap}
.nums{display:flex;gap:150px;margin-top:54px}.nums b{display:block;font-size:128px;line-height:1.05;font-weight:600}.nums span{font-size:36px;color:#444}.visits{display:grid;grid-template-columns:repeat(3,1fr);gap:50px;margin-top:70px}.visits p{font-size:30px;color:#5c5c5c;margin-bottom:12px}.visits strong{display:block;font-size:42px;font-weight:600;margin-top:12px}
.map{display:grid;grid-template-columns:repeat(14,1fr);gap:16px;margin-top:70px}.rg{display:block;height:88px;border-radius:9px;background:#9dc8f7}.key{display:flex;gap:60px;margin-top:44px;font-size:34px}.key i{display:inline-block;width:32px;height:32px;border-radius:6px;margin-right:16px;vertical-align:-5px}
.card{background:#fff;border:2px solid #d4d4d4;border-radius:16px;padding:24px 28px}.card p{font-size:32px;color:#5c5c5c;margin-bottom:14px}.card strong{font-size:48px;font-weight:600}.line{display:grid;grid-template-columns:600px 440px 1fr;gap:80px;align-items:center;margin-top:64px}.line.two{margin-top:50px}.line.tight{grid-template-columns:540px 340px 1fr;gap:60px}th,td b{white-space:nowrap}td:first-child{width:52%}.net{background:#1b64be;color:#fff;border-radius:18px;padding:52px 16px;text-align:center;font-size:40px;line-height:1.3;font-weight:600}.net.alt{background:#0f4a96}
.big b{display:block;font-size:124px;font-weight:600;line-height:1.05}.big span{font-size:36px;color:#444}.big.left{margin-top:30px}.hb{display:grid;grid-template-columns:240px 1080px 1fr;align-items:center;font-size:38px;margin-top:40px}.hb i{display:block;height:74px;border-radius:0 10px 10px 0}.hb b{font-size:70px;font-weight:600}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:70px;margin-top:64px}.cards p{font-size:36px;color:#444}.card>b{display:block;font-size:84px;font-weight:600;margin-top:22px}.card span{font-size:34px;color:#444}.duel{display:grid;gap:34px;margin:34px 0 42px}.duel strong{display:block;font-size:38px}.duel b{font-size:84px;font-weight:600;line-height:1.1}
.pairs{display:grid;gap:26px}table{border-collapse:collapse;font-size:32px;width:100%}th{font-weight:400;color:#5c5c5c;text-align:left;padding:10px 0}td{border-top:2px solid #d4d4d4;padding:22px 12px 22px 0}.rule{margin-top:52px;font-size:42px}.verdict{margin-top:16px;font-size:54px;font-weight:600;color:#1b64be}
.use{display:grid;grid-template-columns:900px 1fr;gap:110px;align-items:center;margin-top:70px}.dots{display:grid;grid-template-columns:repeat(10,1fr);gap:16px}.dot{display:block;height:46px;border-radius:7px;background:#9dc8f7}.say p{font-size:44px;line-height:1.3}.say b{display:block;font-size:150px;font-weight:600;line-height:1.1;margin-top:34px}
ol{list-style:none;margin-top:26px}li{font-size:62px;font-weight:600;letter-spacing:-1px;margin-bottom:26px}li b{display:inline-block;width:90px;color:#1b64be}.close{display:grid;grid-template-columns:620px 1fr;gap:50px;align-items:center;margin-top:62px;border-top:2px solid #d4d4d4;padding-top:44px}.close b{display:block;font-size:170px;line-height:1;font-weight:600;color:#1b64be;letter-spacing:-5px}.close span,.close p{font-size:34px;color:#444}.close strong{font-size:52px;font-weight:600;line-height:1.25}.close p{margin-top:16px}'''
pre = 'const tl=gsap.timeline({paused:true});const up=(s,t,d)=>tl.fromTo(s,{opacity:0,y:28},{opacity:1,y:0,duration:d||.5,ease:"power3.out"},t);const lit=(i,t,g)=>{tl.to("#l"+i,{color:"#ffffff",backgroundColor:"#1b64be",duration:.12},t);if(i<7)tl.to("#l"+i,{color:"#5c5c5c",backgroundColor:"rgba(27,100,190,0)",duration:.12},t+g-.02)};'
H = f'<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080"><script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>{css}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="1920" data-height="1080">{sc}{aud}</div><script>{pre}{chr(10).join(js)}window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;</script></body></html>'
(R/'composition/index.html').write_text(H, encoding='utf-8'); print('total', T, {n: (at[n], ln[n]) for n in N}); print('SNAP', ','.join(f'{at[n]+ln[n]-.35:.2f}' for n in N))
