// 两件事：1. 数据中转：网站的防护会拦 GitHub 的机器，由这个 Cloudflare Worker 代取公开的预测成绩。没有口令一律 404。
// 2. 到点启动做视频：GitHub 自己的定时会晚几个小时，还经常漏掉，由这里去启动。
const API = 'https://api.github.com/repos/parkerjj/stock-shorts/actions/workflows/make.yml/';

export default {
  async scheduled({ scheduledTime }, env) {
    const github = async (path, init) => {
      const r = await fetch(API + path, { ...init, headers: { Authorization: `Bearer ${env.GITHUB_TOKEN}`, Accept: 'application/vnd.github+json', 'User-Agent': 'stock-shorts' } });
      if (!r.ok) throw new Error(`GitHub ${r.status} ${(await r.text()).slice(0, 200)}`);
      return r;
    };
    const since = new Date(scheduledTime).toISOString().slice(0, 19) + 'Z';
    for (let n = 1; ; n++) {
      try {
        // 上一次可能其实启动了，只是没收到回答。Telegram 不查重，启动两次就会发两遍
        if (n > 1 && (await (await github(`runs?event=workflow_dispatch&created=${encodeURIComponent('>=' + since)}`)).json()).total_count) return;
        await github('dispatches', { method: 'POST', body: JSON.stringify({ ref: 'main', inputs: { film: 'answer', publish: 'true' } }) });
        return;
      } catch (e) {
        if (n === 5) throw e;
        console.log(`第 ${n} 次没启动：${e.message}`);
        await scheduler.wait(60_000);
      }
    }
  },
  async fetch(request, env) {
    if (!env.KEY || request.headers.get('X-Key') !== env.KEY) return new Response(null, { status: 404 });
    const symbols = (new URL(request.url).searchParams.get('s') ?? '').split(',').filter((s) => /^[A-Z.]{1,6}$/.test(s)).slice(0, 40);
    try {
      const rows = await Promise.all(symbols.map(async (s) => {
        const r = await fetch(`https://api.aipredictstock.com/api/front/prediction/${s}`);
        if (!r.ok) throw new Error(`${s} ${r.status} ${r.headers.get('cf-mitigated') ?? ''} ${(await r.text()).slice(0, 200)}`);
        return [s, (await r.json()).result.yesterday_result];
      }));
      return Response.json(Object.fromEntries(rows));
    } catch (e) {
      return new Response(String(e), { status: 502 });
    }
  },
};
