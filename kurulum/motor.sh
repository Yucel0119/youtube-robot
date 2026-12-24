#!/usr/bin/env bash
# ACE-Step şarkı motorunu derler ve ayarlar.json'daki modelleri indirir (MIT lisanslı).
set -euo pipefail
cd "$(dirname "$0")/.."
SURUM="${ACE_SURUM:-dea01b490beb0a58dfd6d4b8d37bfb8392236176}"
mkdir -p motor/models
if [ ! -x motor/acestep.cpp/build/ace-synth ]; then
  rm -rf motor/acestep.cpp
  git clone --quiet https://github.com/ServeurpersoCom/acestep.cpp motor/acestep.cpp
  git -C motor/acestep.cpp checkout --quiet "$SURUM"
  git -C motor/acestep.cpp submodule update --quiet --init --recursive --depth 1
  # Motor işlemcinin yalnızca yarısını kullanıyor; iş parçacığı sayısı ACE_THREADS ile verilebilsin (ölçülen hız: 2 kat).
  sed -i 's|int n = (int) std::thread::hardware_concurrency() / 2;|const char * e = getenv("ACE_THREADS"); int n = e ? atoi(e) : (int) std::thread::hardware_concurrency() / 2;|' motor/acestep.cpp/src/backend.h
  grep -q ACE_THREADS motor/acestep.cpp/src/backend.h
  # LLAMAFILE çekirdeği işlemcide ciddi hız kazandırır; varsayılanda kapalıdır.
  cmake -S motor/acestep.cpp -B motor/acestep.cpp/build -DCMAKE_BUILD_TYPE=Release -DGGML_LLAMAFILE=ON > /dev/null
  cmake --build motor/acestep.cpp/build --target ace-lm ace-synth -j "$(nproc)" 2>&1 | tail -2
fi
KAYNAK=https://huggingface.co/Serveurperso/ACE-Step-1.5-GGUF/resolve/main
for m in $(python3 -c "import json;a=json.load(open('ayarlar.json'))['sarki'];print(a['lm'],a['dit'])") Qwen3-Embedding-0.6B-Q8_0.gguf vae-BF16.gguf; do
  [ -s "motor/models/$m" ] && continue
  echo "İndiriliyor: $m"
  curl -fsSL --retry 5 -o "motor/models/$m.yarim" "$KAYNAK/$m"
  mv "motor/models/$m.yarim" "motor/models/$m"
done
echo "Şarkı motoru hazır."
