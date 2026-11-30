#!/usr/bin/env bash
# 학생용 패키지를 새 판으로 바꾼다(교재 실습 패키지를 고쳤을 때).
#   update-student-package.sh <AI_Security_Lab_Student.zip>
# 바꾼 뒤 판 번호(release.yml의 RELEASE, Dockerfile의 LAB_RELEASE)를 올리고 태그를 만든다.
set -euo pipefail
ZIP="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
python3 -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" "$ZIP" "$TMP"
[ -f "$TMP/AI_Security_Lab_Student_Package/README_FIRST.txt" ] || { echo "학생용 패키지 zip이 아닙니다: $ZIP"; exit 1; }
[ -z "$(find "$TMP" -path '*expected*' -o -name 'INSTRUCTOR_ONLY.txt')" ] || { echo "교수자용 자료가 들어 있습니다. 학생용 zip인지 확인하세요."; exit 1; }
rm -rf "$ROOT/lab/AI_Security_Lab_Student_Package"
cp -a "$TMP/AI_Security_Lab_Student_Package" "$ROOT/lab/"
sha256sum "$ZIP" | sed "s#  .*#  $(basename "$ZIP")#" > "$ROOT/lab/SOURCE.sha256"
echo "학생용 패키지를 바꿨습니다: $(cat "$ROOT/lab/SOURCE.sha256")"
