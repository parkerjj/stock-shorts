"""按设计稿拼出一条片子：film.py 语言 栏目  → build/语言-栏目"""
import json, math, os, re, shutil, sys, wave
from fontTools.ttLib import TTFont
from words import CAST, LINES, UI, VOICES
import answer
from draw import *
LANG, FILM = sys.argv[1:]; U = UI[LANG]
_F = TTFont(U['font']); _C, _H, _U = _F.getBestCmap(), _F['hmtx'], _F['head'].unitsPerEm
def width(t, size): return sum(_H[_C[ord(c)]][0] for c in t) / _U * size      # 缺字会直接报错，不会悄悄换字体
def fit(t, size, w=768):
    """放不下就缩小字号，不换行"""
    return min(size, int(size * w / max(width(x, size) for x in t.split('<br>'))))
def ftext(x, y, t, size, color, w=768, **k): return text(x, y, t, fit(t, size, w), color, w=w + 40, **k)
def dur(f): w = wave.open(f); return w.getnframes() / w.getframerate()

class Film:
    def __init__(s, film, bg):
        name, V = f'{LANG}-{film}', CAST[LANG][film]; s.voice = V
        s.name, s.col, s.bg, s.html, s.js, s.audio, s.caps, s.t, s.at = name, U[film], bg, '', [], [], '', 0.12, {}
        s.L = {k: (cap, f'build/voice/{V}/{film}/{k}.wav') for k, cap, _ in LINES[LANG][film]}
        for cap, _ in s.L.values():
            for x in cap.split('|'): assert width(x, 36) <= 700, (x, round(width(x, 36)))
        shutil.rmtree(f'build/{name}/assets', ignore_errors=True); os.makedirs(f'build/{name}/assets')
    def sound(s, f, key, at, vol=1):
        shutil.copy(f, f'build/{s.name}/assets/{key}.wav'); d = round(dur(f), 3)
        s.audio.append(f'<audio id="s-{key}" src="assets/{key}.wav" data-start="{at:.2f}" data-duration="{d}" data-track-index="{3 + len(s.audio) % 2}" data-volume="{vol}"></audio>')
        return d
    def say(s, k, gap=.35, color=WHITE, lead=0):
        """念一句，配字幕，时间往后走"""
        cap, f = s.L[k]; s.t += lead; s.at[k] = s.t; d = s.sound(f, k, s.t)
        s.caps += f'<div class="clip cap" id="cap-{k}" data-start="{s.t:.2f}" data-duration="{d + min(gap, .3):.2f}" data-track-index="2" style="color: {color}; font-size: {fit(cap.replace("|", "<br>"), 44, 700)}px"><span>{cap.replace("|", "<br>")}</span></div>\n'
        s.t += d + gap; return s.at[k], d
    def do(s, code): s.js.append(code)
    def show(s, sel, a, b=None):
        s.do(f"tl.set('{sel}',{{autoAlpha:1}},{a:.2f});" + (f"tl.set('{sel}',{{autoAlpha:0}},{b:.2f});" if b else ''))
    def pop(s, sel, at, frm=.7): s.do(f"tl.fromTo('{sel}',{{autoAlpha:0,scale:{frm}}},{{autoAlpha:1,scale:1,duration:.32,ease:'back.out(2)'}},{at:.2f});")
    def run(s, tr, bl, pts, a, b, t0, t1):
        """球沿着走势从第 a 点走到第 b 点，线跟着露出来"""
        xs, ys = [p[0] for p in pts[a:b+1]], [round(p[1], 1) for p in pts[a:b+1]]
        d = t1 - t0
        if a == 0: s.do(f"gsap.set('{bl}',{{x:{xs[0]:.1f},y:{ys[0]}}});")
        s.do(f"tl.fromTo('{bl}',{{x:{xs[0]:.1f}}},{{x:{xs[-1]:.1f},duration:{d:.2f},ease:'none',immediateRender:{str(a == 0).lower()}}},{t0:.2f});"
             f"tl.to('{bl}',{{keyframes:{{y:{ys},ease:'none'}},duration:{d:.2f},ease:'none'}},{t0:.2f});"
             f"tl.fromTo('{tr}',{{width:{xs[0]:.1f}}},{{width:{xs[-1]:.1f},duration:{d:.2f},ease:'none',immediateRender:{str(a == 0).lower()}}},{t0:.2f});")
    def finish(s, tail=.9):
        """结尾：品牌条长高，念网址"""
        t = s.t - .1; d = s.sound(f'assets/voices/{s.voice}.brand.wav', 'brand', s.t); end = s.t + d + tail
        s.do(f"tl.fromTo('#barbg',{{scaleY:{88/238:.4f}}},{{scaleY:1,duration:.45,ease:'power3.out'}},{t:.2f});tl.fromTo('#barin',{{y:75,scale:1}},{{y:0,scale:1.5,duration:.45,ease:'power3.out'}},{t:.2f});tl.to('#col',{{autoAlpha:0,duration:.15}},{t:.2f});")
        s.html += (f'<div id="bar" style="position: absolute; z-index: 8; left: 0; top: 1010px; width: {W}px; height: 238px; color: {WHITE}; display: flex; align-items: center"><div id="barbg" style="position: absolute; inset: 0; background: {BAR}; transform-origin: 50% 100%"></div>'
                   f'<div id="barin" style="position: relative; margin-left: {X}px; display: flex; align-items: center; gap: 16px; transform-origin: 0 50%"><img src="assets/applogo.png" alt="" style="width: 66px; height: 66px"><span style="font-size: 42px">AIPredictStock.com</span></div>'
                   f'<span id="col" style="position: absolute; right: 300px; top: 176px; line-height: 36px; font-size: {fit(s.col, 30, 130)}px">{s.col}</span></div>\n')
        for f in ('applogo', 'AAPL', 'MSFT', *(x['t'] for x in answer.S)): shutil.copy(f'assets/logos/{f}.png', f'build/{s.name}/assets/')
        shutil.copy(U['font'], f'build/{s.name}/assets/plex.woff2'); shutil.copy('node_modules/gsap/dist/gsap.min.js', f'build/{s.name}/assets/')
        open(f'build/{s.name}/index.html', 'w').write(f'''<!doctype html>
<html lang="{U["html"]}"><head><meta charset="utf-8"><title>AIPredictStock.com {s.col}</title>
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:"Plex TC";src:url("assets/plex.woff2") format("woff2");font-weight:700}}
*{{box-sizing:border-box}} body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:{s.bg}}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:{s.bg};font-family:"Plex TC";font-weight:700}}
.full{{position:absolute;inset:0}} .hide{{visibility:hidden;opacity:0}}
.cap{{position:absolute;z-index:7;left:{X}px;top:1024px;width:700px;height:112px;display:flex;align-items:flex-end;font-size:44px;line-height:1.27}}
.trace{{position:absolute;left:0;top:0;height:1920px;overflow:hidden}} .trace svg{{position:static!important;display:block}}
.dot{{position:absolute;left:0;top:0;width:0;height:0}}
.flood{{position:absolute;width:200px;height:200px;margin:-100px 0 0 -100px;border-radius:50%}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{end:.2f}" data-width="1080" data-height="1920">
{s.html}{s.caps}{chr(10).join(s.audio)}
</div>
<script>
const tl=gsap.timeline({{paused:true}});
{chr(10).join(s.js)}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;
</script></body></html>''')
        print(s.name, round(end, 1), {k: round(v, 1) for k, v in s.at.items()})

def el(id, body, cls='full'): return f'<div class="{cls}" id="{id}">{body}</div>\n'

# ───────── 對答案 ─────────
if FILM == 'answer':
    f = Film('answer', DEEP)
    ST, N = answer.S, answer.ui(LANG); HOURS = list(zip(U['hours'], (18, 30, 42, 54, 66)))[:2 if answer.LATE else 5]
    def stock(i, t, ok):
        (n, d), lo, hi, v, up = N['stocks'][i], ST[i]['lo'], ST[i]['hi'], ST[i]['v'], ST[i]['up']
        a, b = min(lo, *v), max(hi, *v); m = (a + b) / 2; y = lambda p: 862 + (m - p) * px
        px = min(100, 290 / (b - a), *(h / d for h, d in ((80, m - min(v)), (104, max(v) - m)) if d > 0))      # 按波动大小缩放，刚好放在大字和字幕中间，球也不压到字
        pts = [(120 + k / (len(v) - 1) * 560, y(p)) for k, p in enumerate(v)]; top, bot = round(y(hi)), round(y(lo))
        c, g = (WHITE, GREEN) if ok else (INK, YELLOW)
        h = el(f'arrow{i}', arrow(up, '#0b4a3a'))
        h += f'<div class="flood" id="flood{i}" style="left: {pts[-1][0]:.0f}px; top: {pts[-1][1]:.0f}px; background: {g}"></div>'
        h += el(f'arrowb{i}', arrow(up, '#0a9154' if ok else '#f5b90a'), 'full hide')
        h += box(0, top, W, bot - top, f'background: {LANE};') + svg(line([(0, y(0)), (W, y(0))], '#7b9a8c', 3, ' stroke-dasharray="4 12"'))
        if i == 0: h += text(X, top + 14, U['lane'], 32, '#2f6b55')
        h += f'<div class="trace" id="tr{i}">{svg(line(pts, INK, 10))}</div><div class="dot" id="b{i}">{el(f"bi{i}", ball(0, 0, t, 74), "dot")}{el(f"bm{i}", mark(56, 56, "ok" if ok else "no", 36), "dot hide")}</div>'
        h += el(f'ask{i}', ftext(X, 288, U['ask'] if i else N['first'], 60, '#b9d6cb') + ftext(X, 366, f'{n}<br>{d}', U.get('big', 150), WHITE, lh=1.06))
        sp = ' ' if n.isascii() else ''
        h += el(f'ans{i}', ftext(X, 288, f'{n}{sp}{U["close"]} {v[-1]:+.1f}%'.replace('-', '–'), 60, c) + ftext(X, 372, U['right' if ok else 'wrong'], 230, c, lh=1.05), 'full hide')
        if i == 0:
            for k, (lab, idx) in enumerate(HOURS):
                h += el(f'h{k}', text(X, 288, lab, 60, '#b9d6cb') + text(X, 372, f'{v[idx]:+.1f}%', 210, WHITE, lh=1, extra='letter-spacing: -0.02em; font-variant-numeric: tabular-nums'), 'full hide')
        return pts, f'<section class="full" style="left: {i * W}px; right: auto; width: {W}px; overflow: hidden; background: {DEEP}">{h}</section>\n'
    def flip(i, ok, at):
        f.do(f"tl.fromTo('#flood{i}',{{scale:0}},{{scale:20,duration:.45,ease:'power3.in'}},{at:.2f});"
             f"tl.fromTo('#bi{i}',{{scale:1}},{{scale:1.25,duration:.15,yoyo:true,repeat:1,ease:'power2.out'}},{at:.2f});")
        f.show(f'#arrowb{i}', at + .4); f.pop(f'#bm{i}', at + .3, .2); f.pop(f'#ans{i}', at + .3, .85)
        f.sound(f'assets/sounds/{"right" if ok else "wrong"}.wav', f'fx{i}', at + .28, .75 if ok else .32)
    P, pan = [], ''
    for i, s in enumerate(ST):
        t, ok = s['t'], s['ok']
        p, h = stock(i, t, ok); P.append(p); pan += h
    f.html += f'<div class="full" id="cam">{pan}</div>\n'
    a, d = f.say('a1', .3); f.run('#tr0', '#b0', P[0], 0, 18, .3, f.t)
    t0 = f.t; a, d = f.say('a2', .35); step = (f.t - t0) / len(HOURS)
    f.show('#ask0', 0, t0)
    for k in range(len(HOURS)): f.show(f'#h{k}', t0 + k * step, t0 + (k + 1) * step + (.35 if k == len(HOURS) - 1 else 0))
    f.run('#tr0', '#b0', P[0], 18, len(P[0]) - 1, t0, f.t); flip(0, ST[0]['ok'], f.t); f.say('a3', .45, lead=.75)
    for i, (q, r) in enumerate([('b1', 'b2'), ('c1', 'c2')], 1):
        ok = ST[i]['ok']
        f.do(f"tl.to('#cam',{{x:{-W * i},duration:.45,ease:'power3.inOut'}},{f.t - .15:.2f});"); f.t += .3
        t0 = f.t - .1; f.say(q, .5); f.show(f'#ask{i}', 0, f.t + .3); f.run(f'#tr{i}', f'#b{i}', P[i], 0, len(P[i]) - 1, t0, f.t)
        flip(i, ok, f.t); f.say(r, .5, WHITE if ok else INK, lead=.7)
    e = f.t - .1
    end = svg('<g fill="#0b4a3a"><path d="M270 1320 L490 1540 L370 1540 L370 1800 L170 1800 L170 1540 L50 1540 Z"></path><path d="M810 1800 L1030 1580 L910 1580 L910 1320 L710 1320 L710 1580 L590 1580 Z"></path></g>')
    for i, s in enumerate(ST):
        end += f'<div class="dot" id="m{i}" style="left: {208 + i * 215}px; top: 376px">{ball(0, 0, s["t"], 88, "ok" if s["ok"] else "no")}</div>'; f.pop(f'#m{i}', e + .3 + i * .15, .3)
    end += ftext(X, 512, U['end'], 176, WHITE, lh=1.08) + text(X, 924, U['note'], 30, '#b9d6cb')
    if answer.TODAY.get('sample'): f.html += f'<div style="position: absolute; z-index: 9; left: {X}px; top: 1290px; padding: 8px 18px; background: {INK}; color: {WHITE}; font-size: 30px">{U["sample"]}</div>\n'
    f.html += f'<section class="full" id="end" style="z-index: 3; background: {DEEP}">{end}</section>\n'
    f.do(f"tl.fromTo('#end',{{yPercent:100}},{{yPercent:0,duration:.45,ease:'power3.inOut'}},{e:.2f});")
    f.t += .3; f.say('d1', .4); f.say('d2', .08); f.finish()

# ───────── 那一天 ─────────
if FILM == 'day':
    f = Film('day', COBALT)
    GH, SOFT = '#3551e6', '#cfd7ff'
    rows = [r for r in D['aapl97'] if r[0] <= '1997-08-06']
    # 開場
    k = len(rows) - 2; pts = daychart(rows[:-1] + [rows[-1]], len(rows) - 1, 690, 985, 660)
    f.html += el('gh', ghost('1997', GH))
    s1 = f'<div class="trace" id="tr0">{svg(line(pts, WHITE, 10))}</div><div class="dot" id="b0">{ball(0, 0, "AAPL", 78)}</div>'
    s1 += el('q0', text(X, 288, U['date'], 60, SOFT) + ftext(X, 366, U['hook'], 128, WHITE, lh=1.1))
    s1 += el('q1', text(X, 288, U['that'], 60, SOFT) + ''.join(el(f'n{j}', text(X, 366, f'+{v}%', 220, WHITE, lh=1, extra='letter-spacing: -0.02em'), 'full hide') for j, v in enumerate([0, 7, 14, 20, 25, 29, 31, 32, 33])), 'full hide')
    f.html += el('s1', s1)
    f.say('a1', .35); f.run('#tr0', '#b0', pts, 0, k, .3, f.t)
    c1 = f.t - .04
    # 發生了什麼
    s2 = ftext(X, 288, U['who'], 60, SOFT) + ftext(X, 366, U['saved'], 150, WHITE, lh=1.08) + svg(line([(230, 850), (670, 850)], WHITE, 10))
    s2 += f'<div class="dot" id="ms" style="left: 230px; top: 850px">{ball(0, 0, "MSFT", 104)}</div><div class="dot" id="ap" style="left: 670px; top: 850px">{ball(0, 0, "AAPL", 104)}</div>'
    s2 += f'<div id="money" style="position: absolute; left: 334px; top: 812px; width: 232px; height: 76px; border-radius: 38px; background: {WHITE}; color: {INK}; display: flex; align-items: center; justify-content: center; font-size: {fit(U["money"], 40, 204)}px; white-space: nowrap">{U["money"]}</div>'
    boo = [(380, 735, 70), (520, 705, 50), (790, 740, 58), (370, 940, 56), (500, 965, 48)]
    s2 += ''.join(f'<div id="boo{j}" class="hide" style="position: absolute; left: {x}px; top: {y - 20}px; font-size: {z}px; line-height: 1; white-space: nowrap; color: {SOFT}">{U["boo"]}</div>' for j, (x, y, z) in enumerate(boo[:5]))
    f.html += el('s2', s2, 'full hide'); f.show('#s1', 0, c1); f.show('#s2', c1)
    f.pop('#ms', c1, .5); a, d = f.say('b1', .4)
    f.do(f"tl.fromTo('#money',{{x:-110,autoAlpha:0}},{{x:0,autoAlpha:1,duration:.5,ease:'power3.out'}},{a + d * .45:.2f});"); f.pop('#ap', a + d * .7, .8)
    a, d = f.say('b2', .45)
    for j in range(5): f.do(f"tl.fromTo('#boo{j}',{{autoAlpha:0,scale:.4,rotation:{(-1) ** j * 14}}},{{autoAlpha:1,scale:1,duration:.22,ease:'back.out(3)'}},{a + d * .55 + j * .14:.2f});")
    # 跳上去
    c2 = f.t - .1; f.show('#s1', c2); f.do(f"tl.set('#s2',{{autoAlpha:0}},{c2:.2f});tl.set('#q0',{{autoAlpha:0}},{c2:.2f});"); f.show('#q1', c2)
    a, d = f.say('c1', .5); j0, j1 = a + .9, a + 1.9
    f.run('#tr0', '#b0', pts, k, k + 1, j0, j1)
    f.do(f"tl.set('#n0',{{autoAlpha:1}},{c2:.2f});" + ''.join(f"tl.set('#n{j}',{{autoAlpha:0}},{j0 + (j + 1) * .11:.2f});tl.set('#n{j+1}',{{autoAlpha:1}},{j0 + (j + 1) * .11:.2f});" for j in range(8)))
    lab = text(470, 1000 - 46, U['lo'], 40, SOFT, w=140) + el('hi', text(300, 672, U['hi'], 40, WHITE, w=220), 'full hide')
    f.html += el('lab', lab, 'full hide'); f.show('#lab', c2); f.show('#hi', j1)
    # 後來呢
    c3 = f.t - .1; f.do(f"tl.set(['#s1','#lab'],{{autoAlpha:0}},{c3:.2f});")
    M = D['aaplM']; v = [(p, math.log(q)) for p, q in M]; pt = daychart(v, len(v) - 1, 690, 985, 690); base = 0.23493
    base = next(q for p, q in D['aapl97'] if p == '1997-08-06')
    years = [2000, 2004, 2008, 2012, 2016, 2020, 2023, 2026]; hid = []
    s4 = f'<div class="trace" id="tr1">{svg(line(pt, WHITE, 9))}</div><div class="dot" id="b1">{ball(0, 0, "AAPL", 74)}</div>'
    for j, yy in enumerate(years):
        q = [r for r in M if r[0].startswith(str(yy))][-1][1] / base; hid.append(max(i for i, r in enumerate(M) if r[0].startswith(str(yy))))
        lab = U['now'] if yy == 2026 else U['year'].format(yy)
        s4 += el(f'y{j}', ftext(X, 288, lab, 60, SOFT) + ftext(X, 366, U['times'].format(f'{q:,.0f}' if q >= 3 else f'{q:.1f}'), 170, WHITE, lh=1.05, extra='letter-spacing: -0.02em'), 'full hide')
    f.html += el('s4', s4, 'full hide'); f.show('#s4', c3)
    a, d = f.say('d1', .55); r0, r1 = a, a + d * .8
    f.run('#tr1', '#b1', pt, 0, len(pt) - 1, r0, r1)
    for j in range(len(years)):
        s0 = c3 if j == 0 else r0 + (r1 - r0) * hid[j] / (len(pt) - 1); s1_ = r0 + (r1 - r0) * hid[j + 1] / (len(pt) - 1) if j < len(years) - 1 else None
        f.show(f'#y{j}', s0, s1_)
    f.html += el('gh2', ghost('2026', GH), 'full hide'); f.do(f"tl.set('#gh',{{autoAlpha:0}},{r1:.2f});tl.set('#gh2',{{autoAlpha:1}},{r1:.2f});")
    # 結尾
    c4 = f.t - .1
    s5 = ftext(X, 288, U['q'][0], 60, SOFT) + ftext(X, 366, U['q'][1], 176, WHITE, lh=1.08) + f'<div class="dot" id="ask" style="left: {U["qball"][0]}px; top: {U["qball"][1]}px">{ball(0, 0, "AAPL", 100)}</div>' + text(X, 924, U['note'], 30, SOFT)
    f.html += el('s5', s5, 'full hide'); f.do(f"tl.set('#s4',{{autoAlpha:0}},{c4:.2f});"); f.show('#s5', c4); f.pop('#ask', c4 + .1, .4)
    f.say('e1', .5); f.say('e2', .08); f.finish()
