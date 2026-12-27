#!/usr/bin/env bash
# Download the Whisper model from the user's GitHub repo (GitHub is reachable in Claude sandboxes,
# huggingface.co often is not) and rebuild it into models/faster-whisper-<size>/.
#   bash scripts/get_model.sh medium      (≈1.5 GB, best for Arabic)   |   bash scripts/get_model.sh small (≈0.5 GB, faster)
# The repository is public, so no login is needed (set REPO_URL to use a fork or mirror).
set -euo pipefail
SIZE="${1:-medium}"
REPO_URL="${REPO_URL:-https://github.com/ramzyalmonirclinic-spec/Almonir-video-kit}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/models/faster-whisper-$SIZE"
if [ -f "$DEST/model.bin" ]; then echo "already there: $DEST"; exit 0; fi
TMP="$(mktemp -d)"
git clone --depth 1 --single-branch --branch "model-$SIZE" "$REPO_URL" "$TMP/m"
mkdir -p "$DEST"
cat "$TMP"/m/faster-whisper-"$SIZE"/model.bin.part-* > "$DEST/model.bin"
cp "$TMP"/m/faster-whisper-"$SIZE"/{config.json,tokenizer.json,vocabulary.txt} "$DEST/"
( cd "$DEST" && sha256sum -c "$TMP/m/faster-whisper-$SIZE/model.bin.sha256" )
rm -rf "$TMP"
echo "model ready: $DEST"
