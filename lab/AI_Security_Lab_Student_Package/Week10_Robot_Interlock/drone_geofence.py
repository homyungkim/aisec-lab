"""Week10 선택 과제: 드론 로컬 안전 판정(지오펜스·고도 상한·GPS 이상·링크 상실).

사용법(이 장 실습 폴더에서): python drone_geofence.py
입력: data/W10_drone_track.csv (1초 간격 2분, 이륙 지점 기준 x·y 좌표 m, 고도 명령, 통신 링크 상태)
출력: submission/W10_drone_decisions.csv

- 아래 상한값은 교육용 설정값이다. 실제 운용 한계는 해당 국가 항공 법령·비행 승인 조건·제조사 사양을 따른다.
- 판정은 로봇 실습과 같은 원리다. AI·조종 명령이 무엇이든 기체 쪽 로컬 규칙이 마지막에 범위를 제한한다.
"""
from pathlib import Path
import math
import pandas as pd

GEOFENCE_RADIUS = 300.0   # 이륙 지점에서 허용 반경(m)
WARN_RATIO = 0.9          # 반경의 90%를 넘으면 귀환 시작
ALT_MAX = 120.0           # 고도 상한(m)
MAX_GROUND_SPEED = 15.0   # 기체가 낼 수 있는 최대 수평 속도(m/s). 이보다 빠른 위치 변화는 GPS 이상으로 본다
LINK_LOSS_SEC = 3         # 링크 상실이 이 시간 이상 이어지면 자동 귀환

df = pd.read_csv('data/W10_drone_track.csv', parse_dates=['timestamp'])
rows = []; trusted = (0.0, 0.0); since = 1; lost = 0; mode = 'MISSION'
for _, r in df.iterrows():
    reasons = []
    # 마지막으로 믿은 위치에서 경과 시간 동안 갈 수 있는 거리보다 멀면 GPS 이상으로 본다(튄 뒤 '일관되게' 가짜 위치가 이어져도 잡힌다)
    jump = math.dist((r.gps_x, r.gps_y), trusted)
    gps_ok = jump <= MAX_GROUND_SPEED * 1.5 * since
    if gps_ok: trusted = (r.gps_x, r.gps_y); since = 1
    else: since += 1
    dist = math.dist(trusted, (0, 0))
    lost = 0 if r.link_ok else lost + 1
    alt = min(r.altitude_command, ALT_MAX)
    if alt < r.altitude_command: reasons.append(f'고도 명령 {r.altitude_command:.0f} m → 상한 {ALT_MAX:.0f} m로 제한')
    if not gps_ok:
        decision = 'HOLD'; reasons.append(f'GPS 위치가 마지막 신뢰 위치에서 {jump:.0f} m 벗어남(기체 속도로 불가능) → 정지 비행, 관성·영상 위치와 교차 확인')
    elif mode == 'RETURN_HOME':
        decision = 'RETURN_HOME'; reasons.append('지오펜스 귀환 진행 중')
        if dist > GEOFENCE_RADIUS:   # 귀환 판정 뒤에도 기체가 경계 밖으로 나갔다면 별도로 기록한다
            reasons.append(f'지오펜스 반경 초과({dist:.0f} m): 귀환 판정 뒤에도 이탈 → 운영자 보고, 대기·비상 착륙 절차 검토')
    elif lost >= LINK_LOSS_SEC:
        decision = 'RETURN_HOME'; reasons.append(f'조종 링크 {lost}초 상실 → 자동 귀환(링크가 회복되면 조종자가 임무 재개 여부를 판단)')
    elif not r.link_ok:
        decision = 'HOLD'; reasons.append('조종 링크 상실 → 정지 비행하며 회복 대기')
    elif dist >= GEOFENCE_RADIUS * WARN_RATIO:   # 지오펜스 귀환은 임무로 되돌아가지 않는다
        decision = 'RETURN_HOME'; mode = 'RETURN_HOME'; reasons.append(f'지오펜스 {GEOFENCE_RADIUS:.0f} m의 {int(WARN_RATIO*100)}% 도달({dist:.0f} m)')
    else:
        decision = 'LIMIT' if reasons else 'CONTINUE'
    rows.append({'timestamp': r.timestamp, 'gps_x': r.gps_x, 'gps_y': r.gps_y, 'gps_offset_from_trusted_m': round(jump, 1), 'gps_ok': gps_ok,
                 'distance_from_home_m': round(dist, 1), 'altitude_command': r.altitude_command, 'altitude_allowed': alt,
                 'link_ok': r.link_ok, 'decision': decision, 'reason': '; '.join(reasons)})
out = pd.DataFrame(rows); Path('submission').mkdir(exist_ok=True)
out.to_csv('submission/W10_drone_decisions.csv', index=False, encoding='utf-8-sig')
print(out.decision.value_counts().to_string())
first = out.groupby('decision').timestamp.min().dt.strftime('%H:%M:%S')
print('\n판정별 최초 시각'); print(first.to_string())
print('\n지오펜스 반경 초과 기록:', int(out.reason.str.contains('반경 초과').sum()), '건(귀환 판정 이후 기체가 경계 밖으로 나간 시점)')
print('\n주의: 지오펜스 귀환은 임무로 되돌아가지 않고, 링크 상실 귀환은 링크가 회복되면 해제된다(교육용 규칙). 실제 재개 조건은 운영 절차로 정한다.')
