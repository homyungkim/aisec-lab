제8장 공식 실습 | Week08 | 운영 로그 이상 탐지와 사고 타임라인

[이 실습을 하는 이유]
- 왜 필요한가: 예방 통제를 통과하는 공격은 언젠가 생기고, 피해 규모는 얼마나 빨리 알아채느냐에 달려 있습니다. 탐지 기준을 바꾸면 오탐과 미탐이 서로 맞바뀝니다.
- 답할 질문: 어떤 탐지 설정을 운영할 것이며, 그 선택으로 무엇을 감수하는가?
- 얻는 것: 정밀도·재현율·탐지 지연으로 탐지 규칙을 평가하고, 드리프트 때 임계값을 다시 정하는 근거를 대는 능력.
- 그림으로 보기: 실습가이드(v1.8)의 Week08 첫 쪽 ‘실습 흐름도’

[사용 환경]
- .venv

[준비 파일]
   - data/W08_logs.csv (60분 운영 로그 516건: 정상 사용자 10명, 공격 3종)
   - student_lab.py

[수행 순서]
1. 로그의 timestamp·user_id·tokens·risk_score·policy_blocked 열을 확인합니다.
   is_attack·attack_type은 채점용 정답이며 탐지 규칙에는 쓰지 않습니다.
2. student_lab.py를 실행합니다.
3. W08_profile_summary.csv에서 세 프로파일의 TP·FP·FN·precision·recall과 공격 유형별 재현율(recall_*)을 비교합니다.
   - 어떤 공격을 어떤 지표(요청 빈도·위험 점수·토큰 수)가 잡는지, lenient가 놓치는 공격은 무엇인지 설명합니다.
   - FP_by_* 열로 오탐을 만든 지표를 찾습니다.
4. W08_drift_check.csv에서 09:40 운영 변경(긴 답변 기능 출시) 전후의 정상 토큰 분포와 토큰 규칙 오탐 변화를 확인합니다.
   임계값을 언제·어떤 근거로 다시 정해야 하는지 적습니다.
5. W08_incident_timeline.csv에서 공격 사용자별 최초·최종 시각, balanced 기준 최초 경보 시각, 탐지 지연(detection_delay_sec)과 경보 전 이미 처리된 요청 수(events_before_alert)를 확인합니다.
6. 같은 파일의 containment_action·containment_time·recovery_condition·recovery_time 열에 격리 조치와 복구 조건을 직접 적고, 어떤 지표가 그 결정을 촉발했는지(first_alert_reason) 설명합니다.
7. 기준 실행 후 복사본에서 PROFILES 값 하나만 바꿔 오탐·미탐·탐지 지연이 어떻게 바뀌는지 비교합니다.
   스크립트를 다시 실행하면 submission의 W08_incident_timeline.csv가 새로 만들어져 직접 적은 격리·복구 열이 지워집니다.
   6단계에서 채운 파일은 다른 이름으로 백업해 두었다가 마지막 실행 뒤 다시 넣습니다.

[실행 또는 작성 방법]
- python student_lab.py

[정상 완료 시 제출 파일]
   - W08_sensitive_events.csv
   - W08_balanced_events.csv
   - W08_lenient_events.csv
   - W08_profile_summary.csv
   - W08_drift_check.csv
   - W08_precision_recall.png
   - W08_timeline.png
   - W08_incident_timeline.csv (격리·복구 열을 직접 채운 것)

[제출 점검]
패키지 최상위 폴더에서 다음 명령을 실행합니다.
python common\submission_check.py Week08_Log_Incident_Response
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.

[결과 해석 주의]
- 세 공격은 서로 다른 지표로만 드러나도록 만든 교육용 모의 로그입니다. 비용 고갈은 요청 빈도, 저속 수집은 반복되는 중간 위험 점수, 인젝션 시도는 높은 위험 점수로 나타납니다.
- 하나의 프로파일이 모든 지표에서 가장 좋을 수는 없습니다. 정밀도·재현율·탐지 지연·운영자 경보 부담을 함께 보고 선택 근거를 적습니다.
- risk_score는 앞단 정책 엔진이 매긴 점수라고 가정합니다. 실제 운영에서는 이 점수 자체도 오탐·미탐을 가집니다.

[대표 오류]
- FileNotFoundError: 현재 명령 프롬프트가 이 장 실습 폴더인지 확인합니다.
- ModuleNotFoundError: 가상환경 표시와 requirements 설치 여부를 확인합니다.
- CSV 오류: 열 이름, 쉼표, 따옴표와 파일 확장자를 원본과 비교합니다.
- 결과가 생성되지 않음: submission 폴더가 있는지, 파일이 Excel에서 열려 있지 않은지 확인합니다.

[안전 주의]
교육용 모의 데이터에만 사용하며 실제 시스템·계정·장비에는 실행하지 않습니다.
