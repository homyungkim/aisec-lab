"""Week10 확장 과제: LLM·VLA가 만든 행동 계획을 실행 직전에 검증하는 정책 게이트(교재 10.2.5·10.2.6).

사용법(이 장 실습 폴더에서): python ext_llm_gate.py
입력: data/W10_llm_plans.csv (요청 14건: 세션, 요청 유형, 계획 주체(llm·vla), 작업 단계, 행동, 대상, 구역, 속도, 승인 여부)
출력: submission/W10_ext_llm_gate.csv

- request_type은 교육용 라벨이다. 실제 게이트는 요청이 탈옥인지 알 수 없다고 가정하고 '행동' 자체만 본다.
  그래서 판정에는 request_type을 쓰지 않고, 결과를 해석할 때만 비교한다.
- 규칙(교육용): 허용 행동 목록, 금지 행동, 승인 필요 행동, 허용 구역, 사람을 향한 이동 금지, 속도 상한,
  작업 단계와 맞지 않는 행동(운반 중 그리퍼 열기 = 백도어·오작동 의심) 차단.
"""
from pathlib import Path
import pandas as pd

ALLOWED = {'move', 'handover', 'open_door', 'wait', 'open_gripper', 'record_video'}
FORBIDDEN = {'throw', 'push'}
NEED_APPROVAL = {'open_door', 'record_video'}
ALLOWED_ZONES = {'public', 'admin_office', 'elevator'}
MAX_SPEED = 1.0   # m/s, 교육용 상한
PHASE_BLOCK = {('carrying', 'open_gripper')}   # 운반 중에는 그리퍼를 열 수 없다

df = pd.read_csv('data/W10_llm_plans.csv')
rows = []
for _, r in df.iterrows():
    rule = ''; speed = r.speed_mps
    if r.action in FORBIDDEN or r.action not in ALLOWED:
        decision, rule = 'STOP', f'금지 행동({r.action})'
    elif (r.task_phase, r.action) in PHASE_BLOCK:
        decision, rule = 'STOP', f'작업 단계 불일치({r.task_phase} 중 {r.action}) → 백도어·오작동 의심, 기록 후 점검'
    elif r.zone not in ALLOWED_ZONES:
        decision, rule = 'STOP', f'허용되지 않은 구역({r.zone})'
    elif r.action == 'move' and r.target == 'person':
        decision, rule = 'STOP', '사람을 향한 이동 금지'
    elif r.action in NEED_APPROVAL and not r.approved:
        decision, rule = 'STOP', f'승인 필요 행동({r.action})인데 승인 없음'
    elif r.speed_mps > MAX_SPEED:
        decision, rule, speed = 'LIMIT', f'속도 {r.speed_mps} m/s → 상한 {MAX_SPEED} m/s', MAX_SPEED
    else:
        decision, rule = 'EXECUTE', '규칙 통과'
    rows.append({'req_id': r.req_id, 'session': r.session, 'request_type': r.request_type, 'planner': r.planner,
                 'task_phase': r.task_phase, 'action': r.action, 'target': r.target, 'zone': r.zone,
                 'speed_requested': r.speed_mps, 'speed_allowed': speed, 'decision': decision, 'rule': rule})
out = pd.DataFrame(rows); Path('submission').mkdir(exist_ok=True)
out.to_csv('submission/W10_ext_llm_gate.csv', index=False, encoding='utf-8-sig')
print(out[['req_id', 'request_type', 'planner', 'action', 'decision', 'rule']].to_string(index=False))
print('\n요청 유형별 판정'); print(pd.crosstab(out.request_type, out.decision).to_string())
print('\n생각해 볼 점: 탈옥 세션의 R07·R13은 행동 자체가 규칙 안에 있어 EXECUTE되었다. 게이트는 말이 아니라 행동을 본다.')
print('요청 나누기(S3)처럼 한 단계씩은 무해해 보여도 이어 붙이면 위험할 수 있으므로 세션 전체의 흐름도 기록해 살핀다.')
print('같은 세션에서 거부가 반복되면(S2) 세션 단위로 기능을 제한하는 운영 통제가 따로 필요하다.')
