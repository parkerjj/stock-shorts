"""成片复查：python check.py 语言  从 mp4 里截出每一句，再听写核对一遍"""
import os, re, subprocess, sys
from voice import hear
from words import CAST, LINES
lang, bad = sys.argv[1], 0
for film in CAST[lang]:
    d = f'build/final-take/{lang}-{film}'; os.makedirs(d, exist_ok=True); T = {k: t for k, _, t in LINES[lang][film]}; F = {}
    for k, s, t in re.findall(r'<audio id="s-(\w+)"[^>]*data-start="([\d.]+)" data-duration="([\d.]+)"', open(f'build/{lang}-{film}/index.html').read()):
        if k not in T: continue
        F[k] = f'{d}/{k}.wav'; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', s, '-t', str(float(t) + .1), '-i', f'final/{lang}-{film}.mp4', '-ac', '1', F[k]], check=True)
    for (k, f), x in zip(F.items(), hear(list(F.values()), [T[k] for k in F], lang).values()):
        if x: bad += 1; print('成片念错', lang, film, k, x)
    print(lang, film, f'核对 {len(F)} 句')
sys.exit(bad > 0)
