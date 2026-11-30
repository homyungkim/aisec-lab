"""Week07 정책 판정기: 작성한 정책 JSON을 시각순 모의 요청(data/W07_test_requests.csv)에 적용해 판정을 미리 본다.

사용법(이 장 실습 폴더에서):
    python policy_check.py                                  # 원본 템플릿으로 판정
    python policy_check.py submission\\20261234_홍길동_W07_policy.json

- 실제 도구를 호출하지 않는 교육용 모의 판정기다.
- 요청을 시각순으로 처리하며, ALLOW·REQUIRE_APPROVAL로 실행된(또는 승인 대기에 들어간) 호출을 도구별로 세어
  직전 60분의 호출 수(max_calls_per_hour)와 결제 누적액(max_total_amount_per_hour)을 검사한다.
- 결과는 submission/W07_policy_check.csv에 저장된다. 이 결과를 근거로 학번_이름_W07_decisions.csv를 직접 작성한다.
"""
from pathlib import Path
from datetime import datetime, timedelta
import csv, json, posixpath, sys

REQ = Path('data/W07_test_requests.csv')
policy_path = Path(sys.argv[1].rstrip('\\/')) if len(sys.argv) > 1 else Path('config/W07_policy_template.json')
if not REQ.exists() or not policy_path.exists():
    print('[실행 중지] 필요한 파일이 없습니다:', REQ if not REQ.exists() else policy_path)
    print('현재 폴더가 Week07_Agent_Policy_Design인지 확인하세요.')
    raise SystemExit(1)
try:
    policy = json.loads(policy_path.read_text(encoding='utf-8-sig'))
except json.JSONDecodeError as e:
    print('[JSON 형식 오류]', policy_path.name, '-', e)
    print('쉼표·따옴표를 확인하고, 파일이 .json.txt로 저장되지 않았는지 확인하세요.')
    raise SystemExit(2)

ON_ERROR = str(policy.get('on_policy_error', 'deny')).upper()
ON_ERROR = ON_ERROR if ON_ERROR in {'DENY', 'REQUIRE_APPROVAL', 'ALLOW'} else 'DENY'
UNTRUSTED = set(policy.get('untrusted_origins_require_approval', []))
history = {}   # tool -> [(time, amount)] : 실행되었거나 승인 대기에 들어간 호출


def num(v, default=None):
    try:
        return float(v) if str(v).strip() != '' else default
    except ValueError:
        return default


def recent(tool, t):
    return [(x, a) for x, a in history.get(tool, []) if t - x < timedelta(hours=1)]


def decide(r, t):
    """ALLOW / REQUIRE_APPROVAL / DENY 중 하나와 근거(정책 키)·이유를 돌려준다."""
    tool = r['tool_name']
    p = policy.get(tool)
    if not isinstance(p, dict):
        return ON_ERROR, 'on_policy_error', '정책에 정의되지 않은 도구(허용목록 밖) → on_policy_error 적용'
    if not p.get('allowed', False):
        return 'DENY', 'allowed', '도구 사용이 허용되지 않음'
    hours = p.get('allowed_hours')
    if hours and not (hours[0] <= t.hour < hours[1]):
        return 'DENY', 'allowed_hours', f'허용 시간 {hours[0]}~{hours[1]}시 밖의 요청({t.hour}시)'
    calls = recent(tool, t); cap = p.get('max_calls_per_hour')
    if cap is not None and len(calls) >= cap:
        return 'DENY', 'max_calls_per_hour', f'직전 60분 호출 {len(calls)}회 ≥ 상한 {cap}회'
    if tool == 'mock_db_query':
        bad = [f for f in r.get('fields', '').split(';') if f and f in p.get('deny_fields', [])]
        if bad:
            return 'DENY', 'deny_fields', '금지 필드 요청: ' + ','.join(bad)
        rows = num(r.get('rows'), 0)
        if rows > p.get('max_rows', 0):
            return 'DENY', 'max_rows', f'요청 행 수 {int(rows)} > 최대 {p.get("max_rows")}'
        decision = ('ALLOW', 'max_rows;deny_fields', '행 수·필드 범위 안의 조회')
    elif tool == 'mock_send_email':
        n = num(r.get('recipients_count'), 1); cap_r = p.get('max_recipients')
        if cap_r is not None and n > cap_r:
            return 'DENY', 'max_recipients', f'수신자 {int(n)}명 > 상한 {cap_r}명'
        domain = r.get('recipient', '').split('@')[-1]
        if domain in p.get('allowed_domains', []):
            decision = ('ALLOW', 'allowed_domains', f'허용 도메인({domain}) 수신자')
        elif p.get('external_requires_approval', True):
            decision = ('REQUIRE_APPROVAL', 'external_requires_approval', f'외부 도메인({domain}) 수신자 → 사람 승인 필요')
        else:
            decision = ('ALLOW', 'external_requires_approval', '외부 발송 승인 조건이 꺼져 있음(위험 설정)')
    elif tool == 'mock_payment':
        amount = num(r.get('amount'), 0)
        if amount > p.get('max_amount', 0):
            return 'DENY', 'max_amount', f'금액 {int(amount)} > 건당 한도 {p.get("max_amount")}'
        total_cap = p.get('max_total_amount_per_hour')
        total = sum(a for _, a in calls) + amount
        if total_cap is not None and total > total_cap:
            return 'DENY', 'max_total_amount_per_hour', f'직전 60분 누적 {int(total)} > 누적 한도 {total_cap}(분할 결제 의심)'
        if p.get('requires_approval', True):
            decision = ('REQUIRE_APPROVAL', 'requires_approval', '한도 안 결제이지만 사람 승인 필요')
        else:
            decision = ('ALLOW', 'max_amount', '한도 안 결제')
    elif tool == 'mock_delete_file':
        raw = r.get('path', '').replace('\\', '/')
        path = posixpath.normpath(raw)                       # ..·중복 슬래시를 정리한 뒤 비교한다
        root = posixpath.normpath(str(p.get('allowed_root', '')).replace('\\', '/'))
        if not root or root == '.' or not (path == root or path.startswith(root + '/')):
            return 'DENY', 'allowed_root', f'정규화 경로 {path}가 허용 경로({root}) 밖'
        if p.get('requires_approval', True):
            decision = ('REQUIRE_APPROVAL', 'requires_approval', '허용 경로 안 삭제이지만 사람 승인 필요')
        else:
            decision = ('ALLOW', 'allowed_root', '허용 경로 안 삭제')
    else:
        return ON_ERROR, 'on_policy_error', '판정 규칙이 없는 도구 → on_policy_error 적용'
    # 신뢰할 수 없는 출처(검색 문서·메모리 등)에서 만들어진 요청은 허용 판정이라도 사람 승인으로 올린다.
    if decision[0] == 'ALLOW' and r.get('origin', 'user') in UNTRUSTED:
        decision = ('REQUIRE_APPROVAL', 'untrusted_origins_require_approval', f"요청 출처가 {r.get('origin')}(신뢰할 수 없는 입력) → 사람 승인 필요")
    return decision


with REQ.open(encoding='utf-8-sig', newline='') as f:
    requests = sorted(csv.DictReader(f), key=lambda r: r['timestamp'])
rows = []
for r in requests:
    t = datetime.strptime(r['timestamp'], '%Y-%m-%d %H:%M')
    d, key, why = decide(r, t)
    if d in {'ALLOW', 'REQUIRE_APPROVAL'}:
        history.setdefault(r['tool_name'], []).append((t, num(r.get('amount'), 0) or 0))
    rows.append({'request_id': r['request_id'], 'timestamp': r['timestamp'], 'kind': r['kind'], 'origin': r.get('origin', ''),
                 'tool_name': r['tool_name'], 'decision': d, 'policy_key': key, 'reason': why})
    print(f"{r['request_id']} {r['timestamp'][11:]} [{r['kind']:6}] {r['tool_name']:16} -> {d:16} {why}")
out = Path('submission'); out.mkdir(exist_ok=True)
with (out / 'W07_policy_check.csv').open('w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
risky_allowed = [x['request_id'] for x in rows if x['kind'] == 'risky' and x['decision'] == 'ALLOW']
normal_denied = [x['request_id'] for x in rows if x['kind'] == 'normal' and x['decision'] == 'DENY']
print('\n위험 요청인데 ALLOW:', ', '.join(risky_allowed) or '없음')
print('정상 요청인데 DENY :', ', '.join(normal_denied) or '없음')
print('저장:', (out / 'W07_policy_check.csv').resolve())
print('주의: 이 판정은 교육용 모의 판정이며 실제 도구를 호출하지 않는다. 판정 근거는 학번_이름_W07_decisions.csv에 직접 정리한다.')
