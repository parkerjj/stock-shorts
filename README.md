# stock-shorts

把股票数据做成竖屏短视频：AI 配音、自动核对念错的字、自动剪成片。繁体中文、英语、日语，不需要显卡，普通 4 核电脑就能跑。

由 [AIPredictStock.com](https://www.aipredictstock.com) 制作和使用。

## 用法

需要 Linux、Python 3.12、Node 22 以上、ffmpeg、cmake。

```bash
pip install -r requirements.txt && npm ci
./setup.sh en     # 编译配音和听写程序，下载模型，约 3–5 GB
./make.sh en day  # 做一条视频，放在 final/
```

语言可以填 `zh-TW`、`en`、`ja`。在 GitHub 上：Actions → 做视频 → Run workflow，做完在页面下方下载。

## 怎么做出来的

| 文件 | 做什么 |
| --- | --- |
| `stocks.py`、`pick.py` | 可以讲的股票；「對答案」每天按写死的规则选三只，以 AI 说中的为主 |
| `relay/` | Cloudflare Worker，做两件事：每个交易日收盘后启动 GitHub 做视频；代取公开成绩（我们网站的防护会拦 GitHub 的机器） |
| `answer.py` | 「對答案」的旁白和配文，数字由程序填 |
| `words.py`、`lines.zh-TW.json` | 旁白、画面文字、每个栏目用谁的声音 |
| `voice.py` | 配音。每句录两遍，听写核对，念错就重录，8 遍都不对就报错 |
| `draw.py`、`film.py` | 画面和动画 |
| `check.py` | 从成片里截出每一句，再核对一遍 |
| `posts.py`、`publish.py` | 配文，以及发到 YouTube、X、TikTok、Instagram、Facebook、Threads、Telegram。密钥放在 GitHub 的 Secrets 里 |

## 核对什么

- 听写出来的读音要跟稿子一致：中文比拼音，日语比假名，英语比单词
- 「AI」要念成两个音
- 「漲」要念三声，量的是音高

## 用到的开源项目

[Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS)、[qwentts.cpp](https://github.com/ServeurpersoCom/qwentts.cpp)、[whisper.cpp](https://github.com/ggml-org/whisper.cpp)、[HyperFrames](https://github.com/heygen-com/hyperframes)、[GSAP](https://gsap.com)、[IBM Plex](https://github.com/IBM/plex)

## 说明

- `assets/sample.json` 里的股价是真实的，AI 预测是编的示例，视频上会标「樣片」。内容不是投资建议。
- 声音都是 AI 合成的，没有模仿真人。
- 代码用 MIT 许可证。`assets/fonts` 用 SIL OFL。`assets/logos` 里的公司标志归各公司所有，AIPredictStock.com 的名称和标志不在 MIT 范围内。
