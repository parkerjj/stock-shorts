"""「對答案」的旁白、画面文字和配文，数字全部由程序填。没有 build/today.json 就用示例。"""
import json, os, re
from datetime import date
import cn2an
from stocks import STOCKS

TODAY = json.load(open('build/today.json' if os.path.exists('build/today.json') else 'assets/sample.json'))
DAY = date.fromisoformat(TODAY['date']); S = TODAY['stocks']; TURN = DAY.toordinal() % 3    # 开头三种说法轮着用
LATE = len(S[0]['v']) < 70                                   # 下午 1 点提早收盘的日子
ALL = all(s['ok'] for s in S)                              # 三只都说中才叫「今日命中」，有猜错的叫「對答案」
MID = [s['v'][30 if LATE else 54] for s in S]                # 中午 12 点或下午 2 点的涨跌幅
num = lambda x: f'{abs(x):.1f}'.removesuffix('.0')
flat = lambda x: abs(x) < .05

def zh():
    n = [STOCKS[s['t']][1] for s in S]; sp = [f' {x}' if x[-1].isascii() else x for x in n]; go = lambda x: '漲' if x else '跌'; g = go(S[0]['up']); c = S[0]['v'][-1]
    L = [('a1', [f'開盤前，AI 說{sp[0]}會{g}。|結果呢？', f'AI 說{sp[0]}會{g}。|這次準嗎？', f'{n[0]}會漲還是會跌？|AI 說，會{g}。'][TURN]),
         ('a2', ('中午 12 點，' if LATE else '下午 2 點，') + ('幾乎沒動。' if flat(MID[0]) else f'{go(MID[0] > 0)}了 {num(MID[0])}%。') + f'|離收盤還有{"一" if LATE else "兩"}小時。'),
         ('a3', f'收盤{go(c > 0)}了 {num(c)}%，|猜對了。' if S[0]['ok'] else f'收盤卻{go(c > 0)}了 {num(c)}%，|猜錯了。')]
    for k, i in (('b', 1), ('c', 2)):
        s, p, c = S[i], S[i-1], S[i]['v'][-1]
        L += [(k + '1', f'{n[i]}，AI {"也" if s["up"] == p["up"] else ""}說會{go(s["up"])}。'),
              (k + '2', f'{go(c > 0)}了 {num(c)}%，|{"也" if p["ok"] else ""}猜對了。' if s['ok'] else f'結果{go(c > 0)}了 {num(c)}%，|猜錯了。')]
    L += [('d1', f'接下來，{n[0]}會漲還是會跌？|留言告訴我們。'), ('d2', '想看 AI 的預測，就在')]
    read = lambda t: re.sub(r'([\d.]+)%', lambda m: '百分之' + cn2an.an2cn(m[1]).replace('点', '點'), t.replace('|', '')).replace('了 百', '了百').replace('中午 12 點', '中午十二點').replace('下午 2 點', '下午兩點')
    return [[k, t, read(t)] for k, t in L]
def en():
    n = [STOCKS[s['t']][0] for s in S]; go = lambda x: 'up' if x else 'down'; g = go(S[0]['up']); c = S[0]['v'][-1]
    L = [('a1', [f'Before the open, AI said|{n[0]} goes {g}. Did it?', f'AI said {n[0]} goes {g}.|Was it right?', f'{n[0]}: up or down?|AI said {g}.'][TURN]),
         ('a2', ('By noon, ' if LATE else 'By 2 p.m., ') + ('almost flat.' if flat(MID[0]) else f'{go(MID[0] > 0)} {num(MID[0])}%.') + ('|One hour to go.' if LATE else '|Two hours to go.')),
         ('a3', f'It closed {go(c > 0)} {num(c)}%.|AI got it right.' if S[0]['ok'] else f'But it closed {go(c > 0)} {num(c)}%.|AI got it wrong.')]
    for k, i in (('b', 1), ('c', 2)):
        s, p, c = S[i], S[i-1], S[i]['v'][-1]
        L += [(k + '1', f'{n[i]}? AI said it goes {go(s["up"])}{", too" if s["up"] == p["up"] else ""}.'),
              (k + '2', f'{go(c > 0).title()} {num(c)}%. Right{" again" if p["ok"] else ""}.' if s['ok'] else f'But it {"rose" if c > 0 else "fell"} {num(c)}%.|AI got it wrong.')]
    L += [('d1', f'{n[0]} next: up or down?|Leave your guess below.'), ('d2', 'See the next forecasts at')]
    say = lambda t: t.replace('|', ' ').replace('%', ' percent').replace('2 p.m.', '2 PM').replace('up or down', 'up, or down')
    return [[k, t, say(t) + (':' if k == 'd2' else '')] for k, t in L]
def ja():
    n, r = [[STOCKS[s['t']][j] for s in S] for j in (2, 3)]; go = lambda x: '上がる' if x else '下がる'; mv = lambda x: 'のプラス' if x else 'のマイナス'; g = go(S[0]['up']); c = S[0]['v'][-1]
    L = [('a1', [f'取引の前、AIの予想は、|{n[0]}が{g}。結果は？', f'AIは、{n[0]}が|{g}と予想。当たった？', f'{n[0]}は、上がる？下がる？|AIの予想は、{g}。'][TURN]),
         ('a2', ('正午には、' if LATE else '午後2時には、') + ('ほぼ横ばい。' if flat(MID[0]) else f'{num(MID[0])}%{mv(MID[0] > 0)}。') + f'|残り{1 if LATE else 2}時間です。'),
         ('a3', f'結果は、{num(c)}%{mv(c > 0)}。|正解です。' if S[0]['ok'] else f'ところが結果は、{num(c)}%{mv(c > 0)}。|ハズレです。')]
    for k, i in (('b', 1), ('c', 2)):
        s, p, c = S[i], S[i-1], S[i]['v'][-1]
        L += [(k + '1', f'{n[i]}{"も" if s["up"] == p["up"] else "は"}、{go(s["up"])}と予想。'),
              (k + '2', f'{num(c)}%{mv(c > 0)}。|{"これも" if p["ok"] else ""}正解です。' if s['ok'] else f'ところが、{num(c)}%{mv(c > 0)}。|ハズレです。')]
    L += [('d1', f'次の{n[0]}は、上がる？下がる？|コメントで予想してね。'), ('d2', 'AIの予想は、こちらで。')]
    def say(t):
        for a, b in sorted(zip(n, r), key=lambda x: -len(x[0])): t = t.replace(a, b)
        return t.replace('|', '').replace('%', 'パーセント')
    return [[k, t, say(t)] for k, t in L]
LINES = {'zh-TW': zh, 'en': en, 'ja': ja}

# 画面：这天三只股票的名字和方向
WORD = {'zh-TW': (1, '會漲', '會跌', f'{DAY.month} 月 {DAY.day} 日，AI 說'), 'en': (0, 'goes up', 'goes down', f'{DAY:%B} {DAY.day}: AI said'), 'ja': (2, '上がる', '下がる', f'{DAY.month}月{DAY.day}日のAI予想')}
def ui(lang):
    j, up, down, ask = WORD[lang]
    return dict(first=ask, stocks=[(STOCKS[s['t']][j], up if s['up'] else down) for s in S])

def post(lang):
    """发布用的标题、正文、标签"""
    j, up, down, _ = WORD[lang]; n = [STOCKS[s['t']][j] for s in S]; sign = lambda s: f'{s["v"][-1]:+.1f}%'; first = f'{n[0]}{" " if lang == "en" else "は" if lang == "ja" else ""}{up if S[0]["up"] else down}'
    if lang == 'en': return (f'AI said {first}, and it did | {DAY:%b} {DAY.day}',
        f'{DAY:%B} {DAY.day}: {"three pre-market AI calls that came true." if ALL else "we picked three AI calls and checked them after the close."}\n' + '\n'.join(f'{"✅" if s["ok"] else "❌"} {x}: AI said {"up" if s["up"] else "down"}, closed {sign(s)}' for x, s in zip(n, S)) + '\nThe full record is on our site.', ['StockMarket', *(''.join(filter(str.isalnum, x)) for x in n)])
    if lang == 'ja': return (f'AIの予想「{first}」が的中【{DAY.month}月{DAY.day}日】',
        f'{DAY.month}月{DAY.day}日の米国株、{"取引前のAI予想から、的中した3銘柄。" if ALL else "取引前のAI予想から3銘柄を選んで答え合わせ。"}\n' + '\n'.join(f'{"✅" if s["ok"] else "❌"} {x}：予想は{up if s["up"] else down}、終値は{sign(s)}' for x, s in zip(n, S)) + '\nすべての成績は公式サイトで見られます。', ['米国株', *(x.replace('・', '') for x in n)])
    return (f'AI 說{first}，說中了｜{DAY.month}/{DAY.day} {"今日命中" if ALL else "對答案"}',
        f'美股 {DAY.month} 月 {DAY.day} 日，{"開盤前 AI 說中的三檔。" if ALL else "挑三檔 AI 的開盤前預測，收盤後來對答案。"}\n' + '\n'.join(f'{"✅" if s["ok"] else "❌"} {x}：AI 說{up if s["up"] else down}，收盤 {sign(s)}' for x, s in zip(n, S)) + '\n完整成績在官網都查得到。', ['美股', *n])
