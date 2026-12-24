"""Writes composition/index.html from report/data.json. Drawings are schematic; no supplied image is used."""
import json
from pathlib import Path
R = Path(__file__).parent; D = json.loads((R.parent/'report/data.json').read_text()); S = D['steps']; k = next(p for p in D['triage'] if p['check'] == .2)
first, tuned, final = S[0]['acc'], S[4]['acc'], S[-1]['acc']; T = 23.4
import random; U = set(random.Random(3).sample(range(100), 20))
ST = ['Not Started', 'Auguring', 'Piling', 'Piling Cap', 'Rafter', 'Bracing', 'Purlin', 'Module Completed']
xs = [90+i*136 for i in range(10)]; g = lambda i, b, p='s': f'<g class="{p}" id="{p}{i}">{b}</g>'
def table(p):
    o = g(1, ''.join(f'<circle cx="{x}" cy="160" r="21" fill="#5b4a35"/>' for x in xs), p)+g(2, ''.join(f'<path d="M{x} 160l34 -52" stroke="#8b7a62" stroke-width="11"/><circle cx="{x}" cy="160" r="12" fill="#3c3c3c"/>' for x in xs), p)
    o += g(3, ''.join(f'<circle cx="{x}" cy="160" r="19" fill="#fff" stroke="#4a4a4a" stroke-width="5"/>' for x in xs), p)+g(4, ''.join(f'<path d="M{x} 34V286" stroke="#6d7785" stroke-width="15"/>' for x in xs), p)
    o += g(5, ''.join(f'<path d="M{x-34} 226L{x+38} 92" stroke="#48525f" stroke-width="7"/>' for x in xs), p)
    if p == 's': o += g(6, ''.join(f'<path d="M30 {y}H1374" stroke="#fdfdfd" stroke-width="13"/>' for y in (58, 126, 194, 262)))+g(7, ''.join(f'<rect x="{30+i*84.2}" y="{36+j*126}" width="80" height="120" fill="#1d3a63"/>' for i in range(16) for j in range(2)))
    return f'<svg viewBox="0 0 1404 320" width="100%"><rect width="1404" height="320" rx="14" fill="#e6d9c3"/>{o}</svg>'
clip = lambda n, a, b, body: f'<section id="sc{n}" class="scene clip" data-start="{a}" data-duration="{round(b-a, 2)}" data-track-index="{n}">{body}</section>'
bar = lambda i, v, n: f'<div class="col"><b id="n{i}">{v:.1%}</b><div class="bar" id="b{i}" style="height:{v*430:.0f}px{";background:#257de0" if i == 3 else ""}"></div><span>{n}</span></div>'
row = lambda i, n, w: f'<div class="row"><span>{n}</span><i id="v{i}" style="width:{w}px"></i></div>'
sc = [clip(1, 0, 5.95, f'<h1 id="h1">One photo from above.<br>Which of 8 stages is it?</h1><div class="tab">{table("s")}</div><div class="labels">{"".join(f"<span id=l{i}>{n}</span>" for i, n in enumerate(ST))}</div>'),
      clip(2, 5.95, 10.93, f'<h1 id="h2">The photo gives the first answer.<br>The table’s history settles close calls.</h1><div class="flow"><div class="in"><div class="card" id="c1"><p>Photo today</p>{table("q")}</div><div class="card" id="c2"><p>Last survey</p><strong>Rafter</strong></div></div><div class="net" id="net">Fine-tuned<br>vision network</div><div class="out" id="out">{row(1, "Piling Cap", 60)}{row(2, "Rafter", 300)}{row(3, "Bracing", 270)}{row(4, "Purlin", 70)}</div></div><p class="note">Illustration, not a real case</p>'),
      clip(3, 10.93, 15.29, f'<h1 id="h3">Tested only on regions it never saw</h1><div class="cols">{bar(1, first, "First simple model")}{bar(2, tuned, "Fine-tuned on tables")}{bar(3, final, "Final model")}</div><p class="note">Accuracy on 2,395 development photos</p>'),
      clip(4, 15.29, 19.66, f'<h1 id="h4">It knows when it is unsure</h1><div class="use"><div class="dots">{"".join('<i class="dot" data-u="1"></i>' if n in U else '<i class="dot"></i>' for n in range(100))}</div><div class="say"><p id="u1">A person checks the<br>least certain 20%</p><b id="u2">{k["acc"]:.1%}</b><p id="u3">accuracy on the rest</p></div></div>'),
      clip(5, 19.66, T, f'<div class="end"><b id="e1">{final:.1%}</b><h1 id="e2">of stages named correctly,<br>in regions the model never saw</h1><p id="e3">C S Deepak · Skylark Drones AI/ML assignment</p></div><p class="note">Development regions. All drawings are illustrations.</p>')]
sfx = [(4.39, 'impactSoft_medium_001', .4), (8.74, 'click_003', .5), (10.93, 'drop_001', .3), (13.11, 'impactSoft_medium_001', .45), (17.47, 'drop_001', .35), (19.66, 'bong_001', .45)]
aud = f'<audio id="bed" src="assets/music/bed.mp3" data-start="0" data-duration="{T}" data-track-index="10" data-volume="0.3"></audio>'+''.join(f'<audio id="fx{i}" src="assets/sfx/{f}.ogg" data-start="{t}" data-duration="0.5" data-track-index="{11+i}" data-volume="{v}"></audio>' for i, (t, f, v) in enumerate(sfx))
css = '''*{margin:0;padding:0;box-sizing:border-box}html,body{width:1920px;height:1080px;overflow:hidden;background:#fbfbfa}#root{position:relative;width:1920px;height:1080px;background:#fbfbfa;color:#191919;font-family:"Segoe UI",sans-serif}
.scene{position:absolute;inset:0;padding:96px 130px}h1{font-size:76px;line-height:1.18;font-weight:600;letter-spacing:-1.5px}.tab{margin-top:64px}.labels{display:grid;grid-template-columns:repeat(7,1fr) 1.45fr;margin-top:44px;text-align:center;font-size:29px}.labels span{color:#5c5c5c;padding:12px 0;border-radius:10px;white-space:nowrap}
.note{position:absolute;left:130px;bottom:64px;font-size:28px;color:#5c5c5c}.flow{display:grid;grid-template-columns:600px 360px 520px;gap:90px;align-items:center;margin-top:70px}.in{display:grid;gap:34px}.card{background:#fff;border:2px solid #d4d4d4;border-radius:16px;padding:24px 28px}.card p{font-size:30px;color:#5c5c5c;margin-bottom:12px}.card strong{font-size:50px;font-weight:600}
.net{background:#1b64be;color:#fff;border-radius:18px;padding:84px 20px;text-align:center;font-size:40px;line-height:1.35;font-weight:600}.row{display:grid;grid-template-columns:170px 1fr;align-items:center;height:92px;font-size:33px}.row i{display:block;height:44px;border-radius:0 8px 8px 0;background:#9dc8f7}
.cols{display:flex;gap:150px;justify-content:center;align-items:flex-end;margin-top:60px}.col{width:340px;text-align:center}.col b{font-size:78px;font-weight:600}.bar{background:#9dc8f7;border-radius:10px 10px 0 0;margin:10px 0 20px}.col span{font-size:34px}
.use{display:grid;grid-template-columns:900px 1fr;gap:110px;align-items:center;margin-top:90px}.dots{display:grid;grid-template-columns:repeat(10,1fr);gap:16px}.dot{display:block;height:46px;border-radius:7px;background:#9dc8f7}.say p{font-size:44px;line-height:1.3}.say b{display:block;font-size:150px;font-weight:600;line-height:1.1;margin-top:34px}
.end{margin-top:170px}.end b{font-size:230px;font-weight:600;line-height:1;color:#1b64be;letter-spacing:-6px}.end h1{margin-top:20px}.end p{font-size:40px;margin-top:48px;color:#444}'''
js = f'''const tl=gsap.timeline({{paused:true}});const up=(s,t,d=.45)=>tl.fromTo(s,{{opacity:0,y:28}},{{opacity:1,y:0,duration:d,ease:"power3.out"}},t);
const lit=(i,t)=>{{tl.to("#l"+i,{{color:"#ffffff",backgroundColor:"#1b64be",duration:.12}},t);if(i<7)tl.to("#l"+i,{{color:"#5c5c5c",backgroundColor:"rgba(27,100,190,0)",duration:.12}},t+.5)}};
up("#h1",0,.4);lit(0,.45);
// beat-grid: one building stage per beat
[1.09,1.64,2.19,2.73,3.27,3.82,4.39].forEach((t,i)=>{{tl.fromTo("#s"+(i+1),{{opacity:0,y:-16}},{{opacity:1,y:0,duration:.22,ease:"power2.out"}},t);lit(i+1,t)}});
up("#h2",5.98);up("#c1",6.5);up("#c2",7.05);up("#net",7.6);up("#out",7.9);[1,2,3,4].forEach(i=>tl.fromTo("#v"+i,{{scaleX:0}},{{scaleX:1,transformOrigin:"left",duration:.4,ease:"power2.out"}},7.95));
// beat-locked: 8.74 the history tips the close call
tl.to("#c2",{{borderColor:"#1b64be",duration:.2}},8.74);tl.to("#v2",{{width:190,duration:.5,ease:"power2.inOut"}},8.8);tl.to("#v3",{{width:345,backgroundColor:"#1b64be",duration:.5,ease:"power2.inOut"}},8.8);
up("#h3",10.96);// beat-grid and beat-locked: 13.11 final score
[[1,11.46],[2,12.02],[3,13.11]].forEach(([i,t])=>{{tl.fromTo("#b"+i,{{scaleY:0}},{{scaleY:1,transformOrigin:"bottom",duration:.5,ease:"power3.out"}},t);up("#n"+i,t+.2,.35)}});
up("#h4",15.32);tl.fromTo(".dot",{{opacity:0}},{{opacity:1,duration:.2,stagger:.005}},15.6);tl.to(".dot[data-u]",{{backgroundColor:"#f47230",duration:.3,stagger:.02}},16.38);up("#u1",16.38);// beat-locked: 17.47
up("#u2",17.47);up("#u3",17.7);
up("#e1",19.7);up("#e2",20.19);up("#e3",20.75);
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;'''
H = f'<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080"><script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>{css}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="1920" data-height="1080">{"".join(sc)}{aud}</div><script>{js}</script></body></html>'
(R/'composition/index.html').write_text(H, encoding='utf-8'); print('ok')
