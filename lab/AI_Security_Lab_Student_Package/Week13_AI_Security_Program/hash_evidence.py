"""증적 폴더의 파일마다 SHA-256을 계산해 evidence_hashes.csv로 저장한다.

사용법(Week13 폴더에서): python hash_evidence.py evidence
결과 evidence_hashes.csv의 sha256_12 값을 통합 증적 색인의 '무결성 확인' 열에 적는다.
"""
import csv
import hashlib
import sys
from pathlib import Path

if len(sys.argv) != 2:
    print('사용법: python hash_evidence.py 증적폴더')
    raise SystemExit(1)
folder = Path(sys.argv[1])
if not folder.is_dir():
    print('[실행 중지] 폴더가 없습니다:', folder)
    raise SystemExit(1)
rows = []
for p in sorted(x for x in folder.rglob('*') if x.is_file()):
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    rows.append([p.relative_to(folder).as_posix(), p.stat().st_size, h[:12], h])
out = Path('evidence_hashes.csv')
with out.open('w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['file', 'bytes', 'sha256_12', 'sha256'])
    w.writerows(rows)
for r in rows:
    print(r[2], r[0])
print(f'{len(rows)}개 파일 → {out.resolve()}')
