// 数据中转：网站的防护会拦 GitHub 的机器，由这个 Cloudflare Worker 代取公开的预测成绩。没有口令一律 404。
export default {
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
