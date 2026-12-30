#!/usr/bin/env bash
# Tools for the 3D "what if" videos on a GitHub machine (also run by the workflows). Everything is free and open source.
set -euo pipefail
python3 -m pip install --quiet --index-url https://download.pytorch.org/whl/cpu torch==2.6.0 torchaudio==2.6.0
python3 -m pip install --quiet --no-deps chatterbox-tts==0.1.7
python3 -m pip install --quiet "sherpa-onnx==2.0.4" soundfile "numpy<2" librosa==0.11.0 s3tokenizer transformers==5.2.0 diffusers==0.29.0 "resemble-perth>=1.0.0" conformer==0.3.2 safetensors==0.5.3 pyloudnorm omegaconf "setuptools<80" spacy-pkuseg pykakasi==2.3.0 faster-whisper
[ -z "${SKIP_NODE:-}" ] || exit 0  # only the voices
D="$HOME/.cache/gg/node3d"; mkdir -p "$D"; cd "$D"; [ -f package.json ] || npm init -y >/dev/null
npm i --silent three@0.188.0 world-atlas@2 playwright; npx playwright install --with-deps chromium >/dev/null
