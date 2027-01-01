"""「對答案」今天讲哪三只：pick.py  → build/today.json
1. 两只一定讲 AI 说中的。头一只是说中的里面涨跌最大的；另一只优先挑 AI 说法跟它相反的
2. 还有一只按日期轮着来，25% 的机会讲猜错的；猜错的排第二或第三，不排头一个
按日期抽签，同一天重跑结果一样，三种语言、各个平台才对得上。
休市、说中的不到两只，就不出片；开市却等不到成绩，就报错。"""
import json, os, random, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
from stocks import STOCKS

def results():
    """每只股票最近一次的成绩。在 GitHub 上走 relay/ 里的中转，本机直接取"""
    if url := os.environ.get('DATA_URL'):
        for _ in range(3):
            r = requests.get(url, params=dict(s=','.join(STOCKS)), headers={'X-Key': os.environ['DATA_KEY']}, timeout=60)
            if r.ok: return r.json()
            print(r.status_code, r.text[:200]); time.sleep(65)      # 后端每分钟限 60 次，等一分钟再试
        r.raise_for_status()
    out = {}
    for t in STOCKS:
        r = requests.get(f'https://api.aipredictstock.com/api/front/prediction/{t}', timeout=30); r.raise_for_status(); out[t] = r.json()['result']['yesterday_result']
    return out
def prices(t, day):
    """当天每 5 分钟的涨跌幅。Yahoo 的接口不是正式的，换两个地址各试两次"""
    for k in range(4):
        r = requests.get(f'https://query{1 + k % 2}.finance.yahoo.com/v8/finance/chart/{t}', params=dict(interval='5m', range='5d'), headers={'User-Agent': 'Mozilla/5.0'}, timeout=30)
        if r.ok: break
        time.sleep(5)
    r.raise_for_status(); d = r.json()['chart']['result'][0]; ny = ZoneInfo('America/New_York'); old, v = d['meta']['chartPreviousClose'], []
    for s, c in zip(d['timestamp'], d['indicators']['quote'][0]['close']):
        at = datetime.fromtimestamp(s, ny)
        if at.strftime('%H:%M') >= '16:00': continue
        if at.date().isoformat() < day: old = c or old
        elif at.date().isoformat() == day: v.append(c or (v[-1] if v else old))
    return [round((c / old - 1) * 100, 3) for c in v]
def choose(all_, day):
    k = datetime.fromisoformat(day).toordinal() * 2 % len(STOCKS); order = [t for t in [*STOCKS][k:] + [*STOCKS][:k] if t in all_]
    hits, wrong = [[t for t in order if all_[t]['direction_hit'] == x] for x in (True, False)]; draw = random.Random(day)
    if len(hits) < 2: return []
    move = lambda t: abs(all_[t]['actual_change_pct']); turn = lambda ts: next((t for t in ts if move(t) >= .5), ts[0])      # 几乎没动的没看头
    a = max(hits, key=move); hits.remove(a)
    b = max((t for t in hits if all_[t]['direction'] != all_[a]['direction']), key=move, default=hits[0]); hits.remove(b)
    if wrong and (draw.random() < .25 or not hits): return [a, *draw.sample([b, turn(wrong)], 2)]
    return [a, b, turn(hits)]
def pack(t, r, v):
    v[-1] = round(r['actual_change_pct'], 3)           # 最后一点用正式收盘价
    return dict(t=t, up=r['direction'] == 'up', ok=r['direction_hit'], lo=-r['down_pct'], hi=r['up_pct'], v=v)

if __name__ == '__main__':
    day = datetime.now(ZoneInfo('America/New_York')).date().isoformat()
    if not prices('NVDA', day): print(f'{day} 休市，不出片'); sys.exit()
    for n in range(7):                                 # 收盘后要一阵子才对完，没齐就每 10 分钟再看，最多等 1 小时
        if n: time.sleep(600)
        done = {t: r for t, r in results().items() if r and r['trade_date'] == day}; print(f'{day} 有成绩的 {len(done)}/{len(STOCKS)}', flush=True)
        if len(done) >= len(STOCKS) - 3: break
    got = {t: r for t, r in done.items() if r['direction'] and r['actual_change_pct'] is not None and abs(r['actual_change_pct']) >= .05}
    if len(got) < 10: sys.exit(f'{day} 只有 {len(got)} 只股票能讲，不出片')
    out = [pack(t, got[t], prices(t, day)) for t in choose(got, day)]
    if not out: print(f'{day} 说中的不到两只，不出片'); sys.exit()
    for s in out:
        if len(s['v']) < 40: sys.exit(f'{s["t"]} 当天走势只有 {len(s["v"])} 个点，不出片')
    os.makedirs('build', exist_ok=True); json.dump(dict(date=day, stocks=out), open('build/today.json', 'w'))
    print(day, f'{len(got)} 只有成绩，猜对 {sum(r["direction_hit"] for r in got.values())} 只；今天讲', [(s['t'], '涨' if s['up'] else '跌', '对' if s['ok'] else '错', s['v'][-1]) for s in out])
