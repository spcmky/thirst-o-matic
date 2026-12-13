#!/usr/bin/env bash
# Render voice/lines.tsv to MP3 clips with ElevenLabs text-to-speech.
#
# Usage:
#   ELEVENLABS_API_KEY=... ELEVENLABS_VOICE_ID=... voice/generate.sh [options] [clip_id ...]
#
# Options:
#   --force     re-render clips that already exist
#   --dry-run   list what would be rendered; no API calls, no key needed
#
# With clip ids, only those clips are rendered. Output goes to $OUT_DIR
# (default voice/clips/). Copy the MP3s to Home Assistant's media/tree_voice/.
#
# Environment:
#   ELEVENLABS_API_KEY     required (not for --dry-run)
#   ELEVENLABS_VOICE_ID    required (not for --dry-run). Pick or design a warm,
#                          breathless, young-sounding voice.
#   ELEVENLABS_MODEL       default eleven_v3 (understands the [gasps]-style tags)
#   ELEVENLABS_STABILITY   default 0.5 (v3 takes 0.0 creative, 0.5, 1.0 robust)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
LINES="${LINES:-$HERE/lines.tsv}"
OUT_DIR="${OUT_DIR:-$HERE/clips}"
MODEL="${ELEVENLABS_MODEL:-eleven_v3}"
STABILITY="${ELEVENLABS_STABILITY:-0.5}"
API="https://api.elevenlabs.io/v1/text-to-speech"

force=false
dry_run=false
only=()
for arg in "$@"; do
    case "$arg" in
        --force) force=true ;;
        --dry-run) dry_run=true ;;
        -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
        -*) echo "unknown option: $arg" >&2; exit 2 ;;
        *) only+=("$arg") ;;
    esac
done

if ! $dry_run; then
    : "${ELEVENLABS_API_KEY:?set ELEVENLABS_API_KEY}"
    : "${ELEVENLABS_VOICE_ID:?set ELEVENLABS_VOICE_ID}"
    command -v jq >/dev/null || { echo "jq is required" >&2; exit 1; }
fi

wanted() {
    local id="$1" o
    [[ ${#only[@]} -eq 0 ]] && return 0
    for o in "${only[@]}"; do [[ "$o" == "$id" ]] && return 0; done
    return 1
}

mkdir -p "$OUT_DIR"
rendered=0 skipped=0 failed=0
while IFS=$'\t' read -r category id text; do
    [[ -z "$category" || "$category" == \#* ]] && continue
    wanted "$id" || continue
    out="$OUT_DIR/$id.mp3"
    if [[ -s "$out" ]] && ! $force; then
        skipped=$((skipped + 1))
        continue
    fi
    if $dry_run; then
        printf '%-14s %-18s %s\n' "$category" "$id" "$text"
        rendered=$((rendered + 1))
        continue
    fi
    body="$(jq -n --arg text "$text" --arg model "$MODEL" --argjson stability "$STABILITY" \
        '{text: $text, model_id: $model, voice_settings: {stability: $stability}}')"
    tmp="$out.part"
    code="$(curl -sS -o "$tmp" -w '%{http_code}' -X POST \
        "$API/$ELEVENLABS_VOICE_ID?output_format=mp3_44100_128" \
        -H "xi-api-key: $ELEVENLABS_API_KEY" \
        -H "Content-Type: application/json" \
        --data-binary "$body")" || code=000
    if [[ "$code" == 200 ]]; then
        mv "$tmp" "$out"
        echo "ok    $id"
        rendered=$((rendered + 1))
    else
        echo "FAIL  $id (HTTP $code): $(head -c 300 "$tmp" 2>/dev/null)" >&2
        rm -f "$tmp"
        failed=$((failed + 1))
    fi
done < "$LINES"

echo "rendered=$rendered skipped=$skipped failed=$failed" >&2
[[ $failed -eq 0 ]]
