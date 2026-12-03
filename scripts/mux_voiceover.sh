#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "Usage: bash scripts/mux_voiceover.sh <narration.wav|m4a|mp3>"
  exit 1
fi

VO_IN="$1"
EXPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
OUT_DIR="${EXPO_DIR}/build/out"
FFMPEG="/home/zhihua/work/.tools/ffmpeg/ffmpeg"
PIPE="/home/zhihua/work/games/tools/cinematics/cinematics_pipeline.py"

VIDEO_IN="${OUT_DIR}/poincare_exposition_1080p.mp4"
BED_IN="${OUT_DIR}/bgm_bed.wav"
FINAL_OUT="${OUT_DIR}/poincare_exposition_1080p_narrated.mp4"

if [ ! -f "${VIDEO_IN}" ] || [ ! -f "${BED_IN}" ]; then
  echo "Build base video first with: bash video/build.sh full"
  exit 1
fi

"${FFMPEG}" -y -i "${VIDEO_IN}" -i "${BED_IN}" -i "${VO_IN}" \
  -filter_complex "[2:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=9,asplit=2[vo_sc][vo_mix];[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.58[bed];[bed][vo_sc]sidechaincompress=threshold=0.015:ratio=5:attack=20:release=400:makeup=1[duck];[duck][vo_mix]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14.5:TP=-1.5:LRA=9[aout]" \
  -map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 \
  "${FINAL_OUT}"

python3 "${PIPE}" inspect "${FINAL_OUT}" | tee "${EXPO_DIR}/qa/inspect_report_narrated.json"
echo "Narrated master ready: ${FINAL_OUT}"
