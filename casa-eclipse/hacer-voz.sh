#!/bin/bash
# hacer-voz.sh <python con blue-onnx y pyinstaller> <carpeta con los modelos de BlueV3-onnx> <carpeta con las voces .json> <salida>
# Arma la carpeta «voz» del juego: un programa suelto con sus modelos, para que nadie tenga que instalar nada.
set -euo pipefail
py="$1"; modelos="$2"; voces="$3"; sale="$(realpath -m "$4")"; aqui="$(cd "$(dirname "$0")" && pwd)"; t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
fuera=(); for m in onnx huggingface_hub hf_xet phonemizer espeakng_loader renikud_onnx renikud_plus soundfile babel PIL tkinter yaml sympy vosk onnxruntime.quantization onnxruntime.transformers onnxruntime.tools pip setuptools; do fuera+=(--exclude-module "$m"); done
"$py" -m PyInstaller --noconfirm --log-level ERROR --name voz --distpath "$t/d" --workpath "$t/w" --specpath "$t" --collect-data blue_onnx --collect-all polyg2p "${fuera[@]}" "$aqui/voz-motor.py"
rm -rf "$sale"; mv "$t/d/voz" "$sale"; mkdir -p "$sale/modelos" "$sale/voces"
for f in duration_predictor_style.onnx stats.npz text_encoder.onnx tts.json uncond.npz vector_estimator.int8.onnx vocab.json vocoder.onnx; do cp "$modelos/$f" "$sale/modelos/"; done
cp "$voces"/*.json "$sale/voces/"; cp "$aqui/VOZ-LICENCIAS.md" "$sale/"
