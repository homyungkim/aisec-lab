"""Week10 판정 기록(해시 체인) 검증기.

사용법(이 장 실습 폴더에서):
    python verify_log.py submission\\W10_decision_log.jsonl

각 줄의 hash = SHA-256(prev_hash + 나머지 필드의 정렬된 JSON)이 맞는지, prev_hash가 앞 줄의 hash와 이어지는지 확인한다.
변조가 있으면 처음 어긋난 seq를 알려 준다. (교육용: 실제 시스템은 해시만이 아니라 전자서명·신뢰 시각·별도 보관을 함께 쓴다.)
"""
import hashlib, json, sys
from pathlib import Path

if len(sys.argv) != 2 or not Path(sys.argv[1].rstrip('\\/')).exists():
    print('사용법: python verify_log.py submission\\W10_decision_log.jsonl'); raise SystemExit(1)
prev = '0' * 64; n = 0
for line_no, line in enumerate(Path(sys.argv[1].rstrip('\\/')).read_text(encoding='utf-8').splitlines(), 1):
    if not line.strip(): continue
    try:
        e = json.loads(line)
    except json.JSONDecodeError:
        print(f'FAIL line {line_no}: JSON 형식이 깨짐'); raise SystemExit(2)
    if e.get('prev_hash') != prev:
        print(f'FAIL seq {e.get("seq")} (line {line_no}): prev_hash가 앞 기록과 이어지지 않음(삭제·삽입·순서 변경 의심)'); raise SystemExit(2)
    body = {k: v for k, v in e.items() if k not in ('hash', 'prev_hash')}
    h = hashlib.sha256((prev + json.dumps(body, ensure_ascii=False, sort_keys=True)).encode()).hexdigest()
    if h != e.get('hash'):
        print(f'FAIL seq {e.get("seq")} (line {line_no}): 내용과 hash가 일치하지 않음(기록 변조 의심)'); raise SystemExit(2)
    prev = e['hash']; n += 1
print(f'OK: {n}개 기록의 해시 체인이 끊김 없이 이어짐(마지막 hash {prev[:16]}…)')
