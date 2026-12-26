"""画面零件：颜色、文字、球、走势线、箭头"""
import json
D = json.load(open("assets/data.json"))
def src(n): return f"assets/{n}"

INK, WHITE = '#101418', '#ffffff'
BAR = '#0a0f1a'      # App 图标的底色，白色的 A 要在深色上才看得见
DEEP, GREEN, YELLOW, LANE = '#06372b', '#00854a', '#ffc72c', '#e8f6ee'
COBALT, PINK, SKY, STEEL = '#2742d6', '#ffb1c8', '#bfe2f6', '#dbe2e8'
W, H, X, STRIP = 1080, 1920, 120, 1160          # 品牌条永远在 1160–1248，刚好在平台按钮上面

def box(x, y, w, h, extra='', body=''):
    return f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; {extra}">{body}</div>\n'
def text(x, y, s, size, color, w=None, lh=1.08, extra=''):
    w = w or (888 - x)
    return (f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; font-size: {size}px; '
            f'line-height: {lh}; color: {color}; {extra}">{s}</div>\n')
def ball(cx, cy, logo, r=70, badge=None, body=None):
    img = body or f'<img src="{src(logo + ".png")}" alt="" style="width: {round(r*1.2)}px; height: {round(r*1.2)}px; object-fit: contain">'
    out = box(round(cx-r), round(cy-r), 2*r, 2*r, f'box-sizing: border-box; border-radius: 50%; background: {WHITE}; border: 7px solid {INK}; '
              'display: flex; align-items: center; justify-content: center;', img)
    if badge: out += mark(cx + r*.72, cy + r*.72, badge, r*.46)
    return out
def mark(cx, cy, kind, r):
    ok = kind == 'ok'
    path = 'M-9 0 L-3 7 L10 -8' if ok else 'M-7 -7 L7 7 M7 -7 L-7 7'
    return (f'<svg aria-hidden="true" style="position: absolute; left: {cx-r:.0f}px; top: {cy-r:.0f}px" width="{2*r:.0f}" height="{2*r:.0f}" viewBox="-20 -20 40 40">'
            f'<circle r="18" fill="{GREEN if ok else YELLOW}" stroke="{INK}" stroke-width="3"></circle>'
            f'<path d="{path}" fill="none" stroke="{WHITE if ok else INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"></path></svg>\n')
def svg(body):
    return (f'<svg aria-hidden="true" style="position: absolute; left: 0; top: 0" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg>\n')
def line(pts, color, width=9, dash=''):
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{dash}></path>'
def arrow(up, color):
    """画面下方的大箭头：AI 说的方向，被平台盖住也没关系"""
    p = 'M540 1310 L980 1750 L760 1750 L760 2000 L320 2000 L320 1750 L100 1750 Z' if up else 'M540 1860 L980 1500 L760 1500 L760 1200 L320 1200 L320 1500 L100 1500 Z'
    return svg(f'<path d="{p}" fill="{color}"></path>')
def ghost(s, color, size=462, y=1340):
    return text(-10, y, s, size, color, w=1300, lh=1, extra='letter-spacing: -0.05em; white-space: nowrap')
def daychart(rows, n, top, bot, x1=690):
    vals = [v for _, v in rows]; lo, hi = min(vals), max(vals)
    pts = [(x1 * i / n, bot - (v - lo) / (hi - lo) * (bot - top)) for i, (_, v) in enumerate(rows)]
    return pts

# 收盘和当天走势是真实数据；AI 的方向和范围是示例
ASK = {'NVDA': ('輝達', '會漲', -1.6, 5.4), 'ABNB': ('Airbnb', '會跌', -2.6, 1.4), 'AMD': ('AMD', '會跌', -3.4, 1.5)}
