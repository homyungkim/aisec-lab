#!/usr/bin/env bash
# WSL 배포판 rootfs tar를 만든다(실습 이미지를 docker export).
#   build-rootfs.sh <출력 tar 경로> [이미지 태그]
# 이미지 태그를 주지 않으면 build-image.sh로 먼저 만든다.
set -euo pipefail
OUT="$1"; TAG="${2:-}"
dpath() { if command -v cygpath >/dev/null 2>&1; then cygpath -w "$1"; else echo "$1"; fi; }
if [ -z "$TAG" ]; then TAG=aisec-lab:dev; bash "$(dirname "$0")/build-image.sh" "$TAG"; fi
cid="$(docker create "$TAG")"; docker export "$cid" -o "$(dpath "$OUT")"; docker rm "$cid" >/dev/null
echo "rootfs: $OUT ($(du -h "$OUT" | cut -f1))"
