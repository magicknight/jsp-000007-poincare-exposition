#!/usr/bin/env bash
set -euo pipefail

EXPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
AUDIO_DIR="${EXPO_DIR}/build/audio"
OUT_DIR="${EXPO_DIR}/build/out"
QA_DIR="${EXPO_DIR}/qa"
FFMPEG="/home/zhihua/work/.tools/ffmpeg/ffmpeg"
FFPROBE="/home/zhihua/work/.tools/ffmpeg/ffprobe"
PIPE="/home/zhihua/work/games/tools/cinematics/cinematics_pipeline.py"

BED_IN="${OUT_DIR}/bgm_bed.wav"
CLEAN_BASE="${OUT_DIR}/poincare_exposition_1080p_clean_base.mp4"
YT_OUT="${OUT_DIR}/poincare_exposition_1080p_youtube_clean.mp4"

if [ ! -f "${BED_IN}" ] || [ ! -f "${CLEAN_BASE}" ]; then
  echo "Missing ${BED_IN} or ${CLEAN_BASE}. Run: bash video/build.sh youtube"
  exit 1
fi

for lang in en zh fr; do
  VO_IN="${AUDIO_DIR}/narration_${lang}.wav"
  M4A_OUT="${OUT_DIR}/audio_mix_${lang}.m4a"
  if [ ! -f "${VO_IN}" ]; then
    echo "Missing ${VO_IN}. Run: python3 scripts/generate_voiceover.py --lang ${lang}"
    exit 1
  fi

  echo "=== Mixing YouTube MLA audio track [${lang}] -> ${M4A_OUT} ==="
  "${FFMPEG}" -y -hide_banner -loglevel error -i "${BED_IN}" -i "${VO_IN}" \
    -filter_complex "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=9,asplit=2[vo_sc][vo_mix];[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.58[bed];[bed][vo_sc]sidechaincompress=threshold=0.015:ratio=5:attack=20:release=400:makeup=1[duck];[duck][vo_mix]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14.5:TP=-1.5:LRA=9[aout]" \
    -map "[aout]" -vn -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart \
    "${M4A_OUT}"

  "${FFPROBE}" -v error -show_entries format=duration -show_entries stream=codec_name,sample_rate,channels -of default=noprint_wrappers=1 "${M4A_OUT}"
  "${FFMPEG}" -hide_banner -i "${M4A_OUT}" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s*(I:|Threshold:|LRA:|Peak:)" || true
done

echo "=== Muxing subtitle-free 1080p24 YouTube master -> ${YT_OUT} ==="
"${FFMPEG}" -y -hide_banner -loglevel error -i "${CLEAN_BASE}" -i "${OUT_DIR}/audio_mix_en.m4a" \
  -map 0:v -map 1:a -c:v copy -c:a copy -movflags +faststart \
  "${YT_OUT}"

python3 "${PIPE}" inspect "${YT_OUT}" | tee "${QA_DIR}/inspect_report_youtube_clean.json"
echo "YouTube MLA deliverables ready in ${OUT_DIR}"
