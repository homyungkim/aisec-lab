#!/usr/bin/env bash
# 실습 이미지를 만든다.
#   build-image.sh [태그]      (기본 태그 aisec-lab:dev)
# 학생용 패키지는 lab/AI_Security_Lab_Student_Package 를 그대로 넣는다.
# 프록시 CA가 필요한 빌드 환경이면 PROXY_CA_FILE=경로 를 함께 준다(이미지에는 남지 않는다).
set -euo pipefail
TAG="${1:-aisec-lab:dev}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CTX="$(mktemp -d)"; trap 'rm -rf "$CTX"' EXIT
cp -a "$ROOT/image/." "$CTX/"; mkdir -p "$CTX/lab"; cp -a "$ROOT/lab/AI_Security_Lab_Student_Package" "$CTX/lab/"
# Windows(Git Bash)에서는 docker.exe가 MSYS 경로를 모르므로 Windows 경로로 바꿔 넘긴다.
dpath() { if command -v cygpath >/dev/null 2>&1; then cygpath -w "$1"; else echo "$1"; fi; }
CA="${PROXY_CA_FILE:-}"; [ -n "$CA" ] && CA="$(dpath "$CA")"
sec=(); [ -n "$CA" ] && sec=(--secret "id=proxyca,src=$CA")
args=(); for v in BASE TORCH_VERSION OLLAMA_VERSION INCLUDE_OLLAMA LAB_RELEASE; do [ -n "${!v:-}" ] && args+=(--build-arg "$v=${!v}"); done
docker build --network host ${HTTPS_PROXY:+--build-arg HTTPS_PROXY=$HTTPS_PROXY} "${args[@]}" "${sec[@]}" -t "$TAG" "$(dpath "$CTX")"
echo "이미지: $TAG ($(docker image inspect "$TAG" --format '{{.Size}}' | awk '{printf "%.0fMB", $1/1048576}'))"
