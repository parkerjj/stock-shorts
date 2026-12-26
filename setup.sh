#!/bin/bash
# 准备程序和模型：setup.sh 语言（只下载这种语言要用的模型）
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p tools models
get() { # 仓库 固定版本 目录
  [ -d "$3/.git" ] && return; git init -q "$3"; git -C "$3" fetch -q --depth 1 "https://github.com/$1" "$2"; git -C "$3" checkout -q FETCH_HEAD; git -C "$3" submodule -q update --init --depth 1; }
# 不按本机 CPU 编译，换一台机器也能用缓存
make_() { cmake -S "$1" -B "$1/build" -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=OFF -DGGML_AVX2=ON -DGGML_FMA=ON -DGGML_F16C=ON -DGGML_BMI2=ON >/dev/null; cmake --build "$1/build" -j "$(nproc)" --target "$2" | tail -1; }
if [ ! -x tools/qwentts.cpp/build/qwen-tts ]; then
  get ServeurpersoCom/qwentts.cpp f7e9ad57e01b2fb6a3f55785d683e09a19cc0153 tools/qwentts.cpp
  git -C tools/qwentts.cpp apply --check ../../qwentts.patch 2>/dev/null && git -C tools/qwentts.cpp apply ../../qwentts.patch
  make_ tools/qwentts.cpp qwen-tts
fi
if [ ! -x tools/whisper.cpp/build/bin/whisper-cli ]; then
  get ggml-org/whisper.cpp c331e9ca30b539cb5104150cabd654b6d6cd011c tools/whisper.cpp; make_ tools/whisper.cpp whisper-cli
fi
dl() { [ -f "models/$2" ] || { curl -sSL --fail --retry 3 -o "models/$2.part" "https://huggingface.co/$1/$2" && mv "models/$2.part" "models/$2"; }; }
Q=Serveurperso/Qwen3-TTS-GGUF/resolve/b7ee2e8c7459c3bea99da23e3d178125a7d1713c
dl $Q qwen-tokenizer-12hz-Q8_0.gguf & dl ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1 ggml-large-v3-turbo-q5_0.bin &
[ "$1" = en ] || dl $Q qwen-talker-1.7b-base-Q8_0.gguf &
[ "$1" = zh-TW ] || dl $Q qwen-talker-1.7b-customvoice-Q8_0.gguf &
for j in $(jobs -p); do wait "$j"; done; ls -la models
