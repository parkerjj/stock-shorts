"""配音：python voice.py 声音 栏目  → build/voice/声音/栏目/*.wav
每句先录两遍，听写核对；没有一遍念对就接着录，录满 8 遍还不对就报错，不出片。"""
import difflib, functools, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cn2an, numpy as np, torch
from opencc import OpenCC
from pypinyin import lazy_pinyin
from stocks import STOCKS
from words import LINES, VOICES, jread

CPU = len(os.sched_getaffinity(0)); JOBS = max(1, CPU // 2)          # 每个配音进程用 2 个线程，约占 3 GB 内存
torch.set_num_threads(CPU)
S = OpenCC('t2s')
# 模型主要学的是简体，生僻繁体字（噓、軟）会念错，所以先转简体（只换字形，不换用词）
# 涨=上涨的涨（三声）；数只在「数一遍」这种意思时是三声，数字、数据、指数不能换
ZREAD = {'涨': '掌', '倒数': '倒鼠', '数一遍': '鼠一遍', '次数给': '次鼠给'}
def zread(t):
    t = S.convert(t)
    for a, b in ZREAD.items(): t = t.replace(a, b)
    return t

def speak(v, t, out, seed):
    c = VOICES[v]; clone = 'clone' in c; a = f'assets/voices/{v}'
    who = ['--ref-spk', a + '.spk', '--ref-rvq', a + '.rvq', '--ref-text', a + '.ref.txt'] if clone else ['--speaker', c['speaker']]
    subprocess.run(['tools/qwentts.cpp/build/qwen-tts', '--model', f'models/qwen-talker-1.7b-{"base" if clone else "customvoice"}-Q8_0.gguf',
        '--codec', 'models/qwen-tokenizer-12hz-Q8_0.gguf', '--device', 'CPU', *who, '--lang', {'zh-TW': 'Chinese', 'en': 'English', 'ja': 'Japanese'}[c['lang']],
        '--seed', str(seed), '-o', out + '.raw'], input={'zh-TW': zread, 'ja': jread}.get(c['lang'], str)(t), text=True, check=True, capture_output=True, env={**os.environ, 'QWEN_THREADS': '2'})
    # 先裁静音、调速度、调音量，后面核对的就是真正用进视频的声音
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out + '.raw', '-af', f"atempo={c.get('tempo', 1)},silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
        'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,loudnorm=I=-16:TP=-1.5,aresample=48000', '-ac', '1', out], check=True)

def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ar', '16000', '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()

# ───────── 听写核对：转成读音再比 ─────────
def zh(t):
    t = S.convert(t).replace('茨', '兹')               # 盖茨、盖兹是两岸的不同译名
    t = re.sub(r'(\d{4})年', lambda m: ''.join('零一二三四五六七八九'[int(c)] for c in m[1]) + '年', t.replace(',', '') if re.search(r'\d,\d', t) else t)
    t = cn2an.transform(t.replace('A.I.', 'AI'), 'an2cn').replace('两', '二').replace('号', '日')
    return [x.lower() for w in re.findall(r'[A-Za-z]+|[\u4e00-\u9fff]+', t) for x in (lazy_pinyin(w) if not w.isascii() else list(w.upper()) if len(w) < 4 else [w])]
@functools.cache
def normalizer():
    from transformers import WhisperTokenizer
    return WhisperTokenizer.from_pretrained('openai/whisper-large-v3-turbo').normalize
def en(t):
    t = re.sub(r'[^\w\s.%$]', ' ', t.lower().replace('-', ' ').replace(',', '' if re.search(r'\d,\d', t) else ' ')); t = normalizer()(t)
    return re.sub(r'(\d)(st|nd|rd|th)\b', r'\1', t.replace('p.m.', 'pm').replace('p m', 'pm').replace('$', '').replace('write again', 'right again').replace(' a i ', ' ai ')).split()
def kata(t):
    import pyopenjtalk
    return [c for c in pyopenjtalk.g2p(t, kana=True) if re.match(r'[ァ-ヴー]', c)]
def ja(t):
    for en_, _, cap, kana in STOCKS.values(): t = re.sub(f'{re.escape(en_)}|{re.escape(cap)}', kana, t, flags=re.I)
    for a, b in {'AI': 'エーアイ', '%': 'パーセント', '&': 'アンド', 'いちにち': '1日', '1億5000万': '1億5千万', ',': ''}.items(): t = t.replace(a, b)
    return kata(t)
def hear(files, want, lang):
    """听写一批录音，返回每个文件跟稿子不一样的地方；空列表就是念对了"""
    tmp = [f + '.16k.wav' for f in files]
    for f, g in zip(files, tmp): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f, '-ar', '16000', '-ac', '1', g], check=True)
    subprocess.run(['tools/whisper.cpp/build/bin/whisper-cli', '-m', 'models/ggml-large-v3-turbo-q5_0.bin', '-ng', '-t', str(CPU), '-l', lang[:2], '-ac', '768', '-nt', '-np', '-otxt', *tmp], check=True, capture_output=True)
    split = {'zh-TW': zh, 'en': en, 'ja': ja}[lang]; out = {}
    for f, g, t in zip(files, tmp, want):
        s = ' '.join(open(g + '.txt').read().split()); a, b = split(t), split(s)
        out[f] = [f"{' '.join(a[q:w])}→{' '.join(b[e:r])}" for o, q, w, e, r in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o != 'equal']
        os.remove(g); os.remove(g + '.txt')
    return out

# ───────── AI 有没有念成两个音 ─────────
@functools.cache
def ctc(repo):
    from huggingface_hub import hf_hub_download
    from transformers import Wav2Vec2ForCTC
    return Wav2Vec2ForCTC.from_pretrained(repo).eval(), {i: k for k, i in json.load(open(hf_hub_download(repo, 'vocab.json'))).items()}
def sounds(f, repo):
    m, V = ctc(repo); a = load(f)
    with torch.no_grad(): ids = m(torch.tensor((a - a.mean()) / (a.std() + 1e-7))[None]).logits.argmax(-1)[0].tolist()
    return [V[i] for k, i in enumerate(ids) if i != m.config.pad_token_id and (k == 0 or ids[k-1] != i)]
def say_ai(f): return len(re.findall(r'(?:ei5|eɪ|ai5|e) (?:j )?(?:ai5|aɪ|a i)', ' '.join(sounds(f, 'facebook/wav2vec2-lv-60-espeak-cv-ft'))))
def near(f, t):
    """日语：跟稿子的假名读音有多像，AI 念对了几次"""
    for a, b in {'NVIDIA': 'エヌビディア', 'AMD': 'エーエムディー'}.items(): t = t.replace(a, b)
    want = ''.join(chr(ord(c) - 96) if 'ァ' <= c <= 'ヴ' else c for c in kata(jread(t)))
    got = re.sub(r'[\s|]|<.*?>|\[.*?\]', '', ''.join(sounds(f, 'vumichien/wav2vec2-large-xlsr-japanese-hiragana')))
    return difflib.SequenceMatcher(None, want, got, autojunk=False).ratio(), len(re.findall('え[ーいえへ]{0,2}あ[ーいへ]', got))

# ───────── 漲 要念三声：量这个字中段的音高 ─────────
@functools.cache
def aligner():
    import torchaudio
    B = torchaudio.pipelines.MMS_FA; return B.get_model(), B.get_tokenizer(), B.get_aligner()
def tone(f, words, k):
    """第 k 个音节中段比整句平均高多少半音"""
    M, TK, AL = aligner(); a = load(f)
    with torch.inference_mode(): em, _ = M(torch.tensor(a)[None])
    sp = AL(em[0], TK(words)); r = len(a) / em.shape[1] / 16000
    def f0(t0, t1):
        out = []
        for c in np.arange(t0 + .02, t1 - .01, .01):
            i = int(c * 16000); w = a[max(0, i - 320):i + 320]
            if len(w) < 640 or np.sqrt((w ** 2).mean()) < .01: continue
            w = (w - w.mean()) * np.hanning(640); ac = np.correlate(w, w, 'full')[639:]; lo, hi = 16000 // 420, 16000 // 70
            j = lo + int(np.argmax(ac[lo:hi]))
            if ac[j] / ac[0] > .3: out.append(16000 / j)
        return np.array(out)
    st = 12 * np.log2(f0(sp[0][0].start * r, sp[-1][-1].end * r).clip(1)); z = 12 * np.log2(f0(sp[k][0].start * r + .03, sp[k+1][0].start * r).clip(1)) - np.median(st)
    if len(z) < 4: return 0.
    q = max(1, len(z) // 4); return float(np.median(z[len(z)//2 - q//2:len(z)//2 + q//2 + 1]))
def syllables(t):
    out, mark = [], []
    for x in re.findall(r'AI|AMD|Airbnb|[\u4e00-\u9fff]', t):
        if x == '漲': mark.append(len(out)); out.append('zhang'); continue
        out += {'AI': ['ey', 'ai'], 'AMD': ['ey', 'em', 'di'], 'Airbnb': ['er', 'bi', 'en', 'bi']}.get(x) or lazy_pinyin(x)
    return out + ['a'], mark

def main(v, film):
    lang = VOICES[v]['lang']; todo = {k: t for k, _, t in LINES[lang][film]}; takes = {k: [] for k in todo}
    d, o = f'build/take/{v}/{film}', f'build/voice/{v}/{film}'; os.makedirs(d, exist_ok=True); os.makedirs(o, exist_ok=True)
    for n in range(0, 8, 2):
        new = [(k, t, f'{d}/{k}_{s}.wav', 20 + s) for k, t in todo.items() for s in (n, n + 1)]
        with ThreadPoolExecutor(JOBS) as p: list(p.map(lambda x: speak(v, x[1], x[2], x[3]), new))
        bad = hear([x[2] for x in new], [x[1] for x in new], lang)
        for k, t, f, _ in new:
            sim, ai, need, mids = 0, 0, t.count('AI'), []
            if lang == 'ja': sim, ai = near(f, t)
            elif need: ai = say_ai(f)
            if lang == 'zh-TW': w, mark = syllables(t); mids = [tone(f, w, i) for i in mark]
            ok = not bad[f] and ai >= need and all(x < -1.5 for x in mids)
            takes[k].append(dict(f=f, ok=ok, sec=len(load(f)) / 16000, pitch=max(mids, default=0), sim=sim))
            if not ok: print('  念错', k, f[-5], bad[f], f'AI {ai}/{need}', [round(x, 1) for x in mids], flush=True)
        todo = {k: t for k, t in todo.items() if not any(x['ok'] for x in takes[k])}
        if not todo: break
    if todo: sys.exit(f'{v} {film} 这几句录了 8 遍都没念对，请改写法：{todo}')
    for k, xs in takes.items():
        mid = np.median([x['sec'] for x in xs])
        b = min((x for x in xs if x['ok']), key=lambda x: (lang != 'ja' and abs(x['sec'] - mid) > .6, x['pitch'], x['sec'] * .04 - x['sim'] if lang == 'ja' else 0))
        shutil.copy(b['f'], f'{o}/{k}.wav')
        print(v, film, k, f"{sum(x['ok'] for x in xs)}/{len(xs)} 遍对", f"用 {b['f'][-5]}", f"{b['sec']:.1f} 秒", flush=True)

if __name__ == '__main__': main(*sys.argv[1:])
