#!/usr/bin/env bash
set -euo pipefail

EXPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
STAGE="${EXPO_DIR}/build"
QA_DIR="${EXPO_DIR}/qa"
PIPE="/home/zhihua/work/games/tools/cinematics/cinematics_pipeline.py"
FONT_SRC="/home/zhihua/work/games/panzer-diorama-roguelite/assets/fonts"

mkdir -p "${STAGE}/fonts" "${STAGE}/media/plates" "${STAGE}/out" "${QA_DIR}"

cp -f "${EXPO_DIR}/video/index.html" "${STAGE}/index.html"
cp -f "${EXPO_DIR}/video/subs.json" "${STAGE}/subs.json"
cp -f "${EXPO_DIR}/video/mix.py" "${STAGE}/mix.py"

for font in NotoSerifCJKsc-Bold.otf NotoSansCJKsc-Regular.otf IBMPlexMono-Bold.otf; do
  if [ -f "${FONT_SRC}/${font}" ] && [ ! -f "${STAGE}/fonts/${font}" ]; then
    cp -f "${FONT_SRC}/${font}" "${STAGE}/fonts/${font}"
  fi
done

for png in "${EXPO_DIR}/figures/"*.png; do
  cp -f "${png}" "${STAGE}/media/plates/$(basename "${png}")"
done

MODE="${1:-full}"
if [ "${MODE}" = "fast" ]; then
  python3 "${PIPE}" build "${STAGE}" \
    --readcheck-q 'subs=1&lang=en' \
    --readcheck-q 'subs=1&lang=zh' \
    --readcheck-q 'subs=1&lang=fr' \
    --overview-q 'subs=1&lang=en' \
    --overview-range 0:180:10 \
    --strip surgery=68:94:2 \
    --strip lean=124:158:3 \
    --skip-video
elif [ "${MODE}" = "youtube" ] || [ "${MODE}" = "clean" ]; then
  AUDIO_FLAG=""
  if [ -f "${STAGE}/out/bgm_bed.wav" ]; then
    AUDIO_FLAG="--skip-audio"
  fi
  python3 "${PIPE}" build "${STAGE}" \
    --no-readcheck \
    --no-overview \
    ${AUDIO_FLAG} \
    --trailer-out "${STAGE}/out/poincare_exposition_1080p_clean_base.mp4" \
    --trailer-q 'subs=0' \
    --fps 24 \
    --workers 6
else
  python3 "${PIPE}" build "${STAGE}" \
    --readcheck-q 'subs=1&lang=en' \
    --readcheck-q 'subs=1&lang=zh' \
    --readcheck-q 'subs=1&lang=fr' \
    --overview-q 'subs=1&lang=en' \
    --overview-range 0:180:10 \
    --strip surgery=68:94:2 \
    --strip lean=124:158:3 \
    --trailer-out "${STAGE}/out/poincare_exposition_1080p.mp4" \
    --trailer-q 'subs=1&lang=en' \
    --fps 24 \
    --workers 6

  python3 "${PIPE}" inspect "${STAGE}/out/poincare_exposition_1080p.mp4" > "${QA_DIR}/inspect_report.json"
  cp -f "${STAGE}/out/contact_sheet.jpg" "${QA_DIR}/contact_sheet.jpg"
  cp -f "${STAGE}/out/strip_surgery.jpg" "${QA_DIR}/strip_surgery.jpg"
  cp -f "${STAGE}/out/strip_lean.jpg" "${QA_DIR}/strip_lean.jpg"
  cat "${QA_DIR}/inspect_report.json"
fi
