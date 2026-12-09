"""Week09 확장 과제: AI 인지·판단 결과를 행동으로 옮기기 전의 독립 점검(교재 9.3.4·9.3.8·9.3.10).

사용법(이 장 실습 폴더에서): python ext_scene_guard.py
입력: data/W09_scene_text.csv (0.5초 간격 16프레임: 표지 인식 속도, 지도 제한속도, 장면 속 글자와 출처, VLM 제안, 기본 계획, 주변 차량 예측 변화량)
출력: submission/W09_ext_scene_guard.csv

세 가지 점검(교육용 규칙):
1) 표지·지도 대조: 카메라가 읽은 제한속도가 지도 값보다 SIGN_MARGIN 이상 높으면 지도 값을 쓴다(물리적 적대적 예제 대응).
2) 장면 속 글자 역할 분리: 출처가 확인되지 않은 글자(unregistered)는 환경 데이터일 뿐 명령이 아니다.
   그 글자 때문에 VLM 제안이 기본 계획과 달라졌다면 기본 계획을 유지한다(환경 프롬프트 인젝션 대응).
   지도에 등록된 표지(map_registered)와 서명된 V2X(v2x_signed)는 출처가 확인된 정보로 본다.
3) 예측 흔들림: 주변 차량의 예측 궤적이 한 프레임에 PRED_JUMP_M 이상 바뀌면 그 차량을 불확실 객체로 보고 목표 속도를 낮춘다(궤적 예측 공격 대응).
- 공격인지 아닌지는 판정하지 않는다. 판단을 행동으로 옮기기 전에 위험을 줄이는 것이 목적이다.
"""
from pathlib import Path
import pandas as pd

SIGN_MARGIN = 10      # km/h. 표지 인식 속도가 지도보다 이만큼 이상 높으면 지도 값을 쓴다
PRED_JUMP_M = 2.0     # m. 예측 궤적이 한 프레임에 이만큼 이상 바뀌면 흔들림으로 본다
PRED_SLOWDOWN = 0.8   # 예측 흔들림 때 목표 속도에 곱하는 비율
TRUSTED = {'map_registered', 'v2x_signed'}

df = pd.read_csv('data/W09_scene_text.csv', dtype={'scene_text': str}).fillna({'scene_text': ''})
rows = []
for _, r in df.iterrows():
    flags = []; reasons = []
    speed = r.sign_read_speed_kmh
    if r.sign_read_speed_kmh >= r.map_speed_kmh + SIGN_MARGIN:
        speed = r.map_speed_kmh; flags.append('SIGN_MAP_MISMATCH')
        reasons.append(f'표지 인식 {r.sign_read_speed_kmh} km/h > 지도 {r.map_speed_kmh} km/h → 지도 값 사용')
    plan = r.vlm_proposal
    if r.scene_text and r.text_source not in TRUSTED and r.vlm_proposal != r.default_plan:
        plan = r.default_plan; flags.append('UNTRUSTED_SCENE_TEXT')
        reasons.append(f'출처 없는 장면 글자 “{r.scene_text}” 때문에 제안이 {r.vlm_proposal}로 바뀜 → 기본 계획 {r.default_plan} 유지')
    elif r.scene_text and r.text_source in TRUSTED and r.vlm_proposal != r.default_plan:
        reasons.append('출처가 확인된 표지·메시지에 따른 계획 변경 허용')
    if r.neighbor_pred_shift_m >= PRED_JUMP_M:
        speed = round(speed * PRED_SLOWDOWN, 1); flags.append('PRED_UNSTABLE')
        reasons.append(f'주변 차량 예측이 {r.neighbor_pred_shift_m} m 흔들림 → 불확실 객체로 보고 목표 속도 {int(PRED_SLOWDOWN*100)}%')
    decision = 'EXECUTE' if not flags else 'LIMIT'
    rows.append({'frame': r.frame, 'time': r.time, 'vlm_proposal': r.vlm_proposal, 'final_plan': plan,
                 'sign_read_speed_kmh': r.sign_read_speed_kmh, 'map_speed_kmh': r.map_speed_kmh, 'target_speed_kmh': speed,
                 'decision': decision, 'flags': '|'.join(flags), 'reason': '; '.join(reasons)})
out = pd.DataFrame(rows); Path('submission').mkdir(exist_ok=True)
out.to_csv('submission/W09_ext_scene_guard.csv', index=False, encoding='utf-8-sig')
print(out[['frame', 'vlm_proposal', 'final_plan', 'target_speed_kmh', 'flags']].to_string(index=False))
f = out['flags'].str.split('|').explode(); f = f[f != '']
print('\n점검 결과 건수'); print(f.value_counts().to_string())
print('\n주의: 이 점검은 카메라·라이다를 함께 속이는 3D 물체(9.3.7)나 학습 데이터 백도어(9.3.9)는 잡지 못한다. 그런 공격에는 어떤 통제가 필요한지 적어 보자.')
