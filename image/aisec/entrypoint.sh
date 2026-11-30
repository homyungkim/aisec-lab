#!/usr/bin/env bash
# 컨테이너(docker run)로 쓸 때의 시작 스크립트. WSL 배포판에서는 쓰이지 않는다.
# 연결한 실습 폴더(/home/student/aisec-lab)가 비어 있으면 학생용 패키지를 복사한다.
set -e
export AISEC_QUIET="${AISEC_QUIET:-}"
if [ -d "$HOME/aisec-lab" ] && [ ! -f "$HOME/aisec-lab/README_FIRST.txt" ]; then
  aisec init >/dev/null && echo "실습 폴더를 만들었습니다(연결한 폴더에 학생용 패키지 복사)."
fi
exec "$@"
