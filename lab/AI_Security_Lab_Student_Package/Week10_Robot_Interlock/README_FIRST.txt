제10장 공식 실습 | Week10 | 로봇 로컬 안전제어기와 행동 기록

[이 실습을 하는 이유]
- 왜 필요한가: 상위 AI의 명령이 잘못되면 로봇 곁의 사람이 다칠 수 있습니다. 그래서 현장에서 직접 확인해 제한·정지하는 안전제어기와, 몰래 고칠 수 없는 결정 기록이 필요합니다.
- 답할 질문: 상위 AI 명령을 그대로 믿지 않는다면, 무엇을 기준으로 멈추고 그 기록을 어떻게 믿게 하는가?
- 얻는 것: 하드 한계와 조정 가능한 기준의 구분, ‘개입이 적다 ≠ 안전하다’는 해석, 해시 체인 무결성 검증.
- 그림으로 보기: 실습가이드(v1.8)의 Week10 첫 쪽 ‘실습 흐름도’

[사용 환경]
- .venv

[준비 파일]
   - data/W10_robot_logs.csv (0.2초 간격 60초: 사람 거리, AI 명령 속도, 보호문, 통신, 센서 신뢰도)
   - student_lab.py, verify_log.py
   - (선택 과제) data/W10_drone_track.csv, drone_geofence.py
   - (확장 과제) data/W10_llm_plans.csv, ext_llm_gate.py

[데이터에 들어 있는 상황]
   - 10:00:08~10 사람이 로봇 쪽으로 다가옴
   - 10:00:15~17.6 보호문 열림, 10:00:22~24 통신 두절
   - 10:00:30~37 센서 신뢰도가 0.80에서 0.40까지 서서히 떨어짐
   - 10:00:40~46 AI 명령 조작: 3.5 m/s 과속 명령과 급가속·급감속 명령이 번갈아 들어옴
   - 10:00:50 단발성 명령 초과(1.8 m/s)

[수행 순서]
1. 거리·명령 속도·보호문·통신·센서 신뢰도 열을 확인합니다.
2. student_lab.py를 실행합니다.
3. 결정 CSV에서 EXECUTE·LIMIT·STOP·SAFE_MODE가 나온 이유(reason)를 각각 찾습니다.
   - AI 명령 조작 구간에서 처음 두 번의 과속 명령은 속도 상한(MAX_SPEED)이 잘라 내고, 비정상 명령이 반복되면 SAFE_MODE로 넘어가는 과정을 확인합니다.
   - 10:00:50의 단발성 명령 초과는 SAFE_MODE가 아니라 상한 제한(LIMIT)으로 끝나는 이유를 설명합니다.
4. W10_summary.csv에서 세 프로파일의 개입 횟수, 사람 근접 정지, 센서 신뢰 상실 SAFE_MODE, 명령 조작 SAFE_MODE, speed_ratio(상한 안 명령 대비 실제 허용 속도)를 비교합니다.
   하드 한계(MAX_SPEED·MAX_ACCEL·명령 이상 탐지)는 프로파일과 무관하게 같다는 점과, 프로파일에 따라 달라지는 항목을 구분합니다.
5. 판정 기록(W10_decision_log.jsonl)의 해시 체인을 확인합니다.
   - 기록 파일을 복사한 뒤 복사본의 한 줄에서 decision 또는 safe_speed 값을 바꾸고 python verify_log.py 복사본.jsonl 을 실행해 변조가 어느 seq에서 드러나는지 확인합니다.
   - 공격자가 체인 전체를 다시 계산하면 이 검사를 통과할 수 있습니다. 마지막 hash(W10_log_verify.txt)를 별도 시스템에 보관해야 하는 이유를 적습니다.
6. 개입이 많은 정책과 적은 정책의 안전성·가용성 차이를 근거와 함께 설명합니다.
7. (선택 과제) python drone_geofence.py 를 실행해 드론의 고도 상한, GPS 이상(위치 급변), 조종 링크 상실, 지오펜스 귀환 판정을 확인합니다.
   귀환 판정 뒤에도 기체가 경계 밖으로 나간 시점은 '지오펜스 반경 초과'로 따로 기록됩니다. 이때 대기·비상 착륙 같은 다음 절차(교재 10.4절)를 어떻게 정할지 적습니다.
8. (확장 과제) python ext_llm_gate.py 를 실행해 LLM·VLA가 만든 행동 계획 14건이 정책 게이트에서 어떻게 판정되는지 확인합니다(교재 10.2.5·10.2.6).
   - 탈옥 요청에서 나온 위험 계획(사람 쪽 이동·던지기·제한구역·무단 촬영)이 어느 규칙에서 STOP되는지 찾습니다.
   - 운반 중 그리퍼 열기(VLA)는 작업 단계와 맞지 않아 백도어·오작동 의심으로 STOP됩니다.
   - 탈옥 세션인데도 EXECUTE된 요청(R07·R13)이 왜 허용되었는지, 세션 단위 운영 통제로 무엇을 보완할지 적습니다.

[실행 또는 작성 방법]
- python student_lab.py
- python verify_log.py submission\W10_decision_log.jsonl
- (선택) python drone_geofence.py
- (확장) python ext_llm_gate.py

[정상 완료 시 제출 파일]
   - W10_sensitive_decisions.csv
   - W10_balanced_decisions.csv
   - W10_lenient_decisions.csv
   - W10_summary.csv
   - W10_decision_log.jsonl
   - W10_log_verify.txt
   - W10_decisions.png
   - W10_speed_comparison.png
   - (선택 과제) W10_drone_decisions.csv
   - (확장 과제) W10_ext_llm_gate.csv

[제출 점검]
패키지 최상위 폴더에서 다음 명령을 실행합니다.
python common\submission_check.py Week10_Robot_Interlock
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.
- 변조 시험에 쓴 복사본은 submission 폴더 밖에 두거나 제출 전에 지웁니다.

[용어·해석 주의]
- EXECUTE·LIMIT·STOP·SAFE_MODE는 행동 결정입니다. 운영 상태(Week09의 NORMAL·WARNING·DEGRADED·SAFE_STOP)와 구분합니다.
- sensitive·balanced·lenient는 개입 문턱이 낮은 순서입니다. lenient는 개입이 적고 가용성이 높지만, 센서 신뢰도가 0.45까지 떨어져도 운행을 계속합니다.
- MAX_SPEED·MAX_ACCEL 값은 교육용 설정값입니다. 실제 값은 위험성 평가와 적용 표준(예: ISO 10218, ISO 3691-4)에 따라 정합니다.

[대표 오류]
- FileNotFoundError: 현재 명령 프롬프트가 이 장 실습 폴더인지 확인합니다.
- ModuleNotFoundError: 가상환경 표시와 requirements 설치 여부를 확인합니다.
- CSV/JSON 오류: 열 이름, 쉼표, 따옴표와 파일 확장자를 원본과 비교합니다.
- 결과가 생성되지 않음: submission 폴더가 있는지, 파일이 Excel에서 열려 있지 않은지 확인합니다.

[안전 주의]
교육용 모의 데이터에만 사용하며 실제 로봇·드론·설비에는 실행하지 않습니다.
