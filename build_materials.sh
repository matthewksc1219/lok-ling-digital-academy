#!/usr/bin/env bash
set -euo pipefail
export MATERIALS_OUT="$PWD/materials-out"
python3 materials-src/generate.py all
# Slide PDF from PPTX
find materials-out -name '*-Slide.pptx' -print0 | while IFS= read -r -d '' f; do
  soffice --headless --convert-to pdf --outdir "$(dirname "$f")" "$f" >/dev/null
  mv "$(dirname "$f")/$(basename "${f%.pptx}").pdf" "${f%.pptx}.pdf" 2>/dev/null || true
done
mkdir -p release-assets
declare -A MAP=( [Canva]=canva [豆包]=doubao [剪映CapCut]=capcut [美圖秀秀]=meitu [港話通]=ganghuatong [DeepSeek]=deepseek [微信]=wechat [Google相簿]=google-photos [防騙視伏App]=scamshield [YouTube]=youtube [智方便與醫健通]=gov-apps [八達通與AlipayHK]=payment [即夢AI]=jimeng [Zoom視像會議]=zoom )
for d in materials-out/*/; do
  name="$(basename "$d")"; id="${MAP[$name]:-}"
  [ -n "$id" ] || { echo "unknown folder $name"; exit 1; }
  (cd materials-out && zip -qr "../release-assets/lok-ling-${id}-4-lessons.zip" "$name")
done
(cd materials-out && zip -qr ../release-assets/lok-ling-all-56-lessons.zip .)
ls -lh release-assets
echo "notes pdf: $(find materials-out -name '*-筆記.pdf' | wc -l) pptx: $(find materials-out -name '*.pptx' | wc -l) slide pdf: $(find materials-out -name '*-Slide.pdf' | wc -l)"
