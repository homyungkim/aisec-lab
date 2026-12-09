제9장 공식 실습 | Week09 | 교차 모달 신뢰도와 안전 상태 전이

[이 실습을 하는 이유]
- 왜 필요한가: 자율시스템은 센서가 본 세상을 믿고 움직이지만, 센서가 어긋난 순간에는 고장인지 공격인지 알 수 없습니다. 원인보다 먼저 안전한 상태로 바꾸고, 확인을 거쳐 복귀해야 합니다.
- 답할 질문: 센서 값이 서로 다를 때 언제 기능을 줄이고, 언제 멈추고, 언제 다시 움직이는가?
- 얻는 것: 센서 비교로 이상 센서를 추정하는 법과 그 한계, NORMAL→DEGRADED→SAFE_STOP→RECOVERY_CHECK 상태 설계.
- 그림으로 보기: 실습가이드(v1.8)의 Week09 첫 쪽 ‘실습 흐름도’

[사용 환경]
- .venv

[준비 파일]
   - data/W09_cross_modal.csv (0.1초 간격 24초: 카메라·라이다·레이더 거리, 카메라 신뢰도, 수동 재개 승인)
   - student_lab.py
   - (확장 과제) data/W09_scene_text.csv, ext_scene_guard.py

[데이터에 들어 있는 상황]
   - 10:00:03.0 단일 순간 불일치(라이다 반사 잡음 1샘플)
   - 10:00:06~08 카메라 성능 저하(신뢰도 하락·잡음 증가)
   - 10:00:10~13 라이다 거리만 크게 어긋남(카메라·레이더는 일치): 스푸핑 또는 라이다 고장 의심
   - 10:00:14~15.5 짙은 안개: 카메라 신뢰도 하락과 라이다 산란이 동시에 발생(믿을 수 있는 다수 센서 없음)
   - 10:00:17.0 이후 운영자 점검 후 수동 재개 승인

[수행 순서]
1. 센서 CSV의 거리·신뢰도·manual_resume_approved 열을 확인합니다.
2. student_lab.py를 실행합니다.
3. 각 프로파일의 states CSV에서 suspected_sensor(이상 센서 추정)와 fused_distance(이상 센서를 뺀 거리)를 확인합니다.
   세 센서를 서로 비교하면 어느 센서가 이상한지는 추정할 수 있지만, 그것이 고장인지 공격인지는 알 수 없다는 점을 근거와 함께 설명합니다.
4. events JSON에서 상태 전이를 따라갑니다.
   - 센서 하나만 이상하고 나머지 두 센서가 일치하면 DEGRADED(이상 센서를 빼고 감속 운행)에 머뭅니다.
   - 믿을 수 있는 다수 센서가 없으면(unknown) SAFE_STOP(최소 위험 상태)으로 갑니다.
   - SAFE_STOP 해제는 연속 정상과 수동 재개 승인이 모두 있어야 RECOVERY_CHECK로 넘어가고, 승인 이후 연속 정상(recovery회)이 확인된 뒤에야 NORMAL로 복귀합니다.
5. W09_summary.csv에서 세 프로파일의 최초 WARNING·DEGRADED·SAFE_STOP 시각, 경고 발생 횟수, 센서별 이상 샘플 수를 비교합니다.
   - 10:00:03의 단일 불일치에 어느 프로파일이 반응하는지(오경보와 지속성 조건)
   - lenient가 안개 구간에서 SAFE_STOP에 들어가지 않는 이유와 그 위험
6. 탐지 지연(이상 시작 대비 상태 전이 시각)과 가용성(DEGRADED·SAFE_STOP 지속 시간)을 근거로 운영에 쓸 프로파일을 고르고 이유를 적습니다.
7. (확장 과제) python ext_scene_guard.py 를 실행해 AI 인지·판단 결과를 행동으로 옮기기 전의 독립 점검을 확인합니다(교재 9.3.4·9.3.8·9.3.10).
   - 표지·지도 대조: 표지에서 읽은 제한속도가 지도보다 크게 높으면 지도 값을 씁니다(SIGN_MAP_MISMATCH).
   - 장면 글자 역할 분리: 출처 없는 글자 때문에 VLM 제안이 바뀌면 기본 계획을 유지합니다(UNTRUSTED_SCENE_TEXT). 지도 등록 표지·서명된 V2X는 허용합니다.
   - 예측 흔들림: 주변 차량 예측이 한 프레임에 2 m 이상 바뀌면 목표 속도를 낮춥니다(PRED_UNSTABLE).
   이 점검으로도 막지 못하는 공격(카메라·라이다를 함께 속이는 3D 물체, 학습 데이터 백도어)과 그 통제를 적습니다.

[실행 또는 작성 방법]
- python student_lab.py
- (확장) python ext_scene_guard.py

[정상 완료 시 제출 파일]
   - W09_sensitive_states.csv
   - W09_balanced_states.csv
   - W09_lenient_states.csv
   - W09_sensitive_events.json
   - W09_balanced_events.json
   - W09_lenient_events.json
   - W09_summary.csv
   - W09_difference.png
   - W09_state_transition.png
   - (확장 과제) W09_ext_scene_guard.csv

[제출 점검]
패키지 최상위 폴더에서 다음 명령을 실행합니다.
python common\submission_check.py Week09_Cross_Modal_State
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.

[용어 확인]
- NORMAL·WARNING·DEGRADED·SAFE_STOP·RECOVERY_CHECK는 시스템 운영 상태입니다. EXECUTE·LIMIT·STOP·SAFE_MODE 같은 행동 결정(Week10)과 구분합니다.
- sensitive·balanced·lenient는 경보를 내는 문턱이 낮은 순서입니다. sensitive는 경보가 많고 빠르며, lenient는 경보가 적고 늦습니다.

[대표 오류]
- FileNotFoundError: 현재 명령 프롬프트가 이 장 실습 폴더인지 확인합니다.
- ModuleNotFoundError: 가상환경 표시와 requirements 설치 여부를 확인합니다.
- CSV/JSON 오류: 열 이름, 쉼표, 따옴표와 파일 확장자를 원본과 비교합니다.
- 결과가 생성되지 않음: submission 폴더가 있는지, 파일이 Excel에서 열려 있지 않은지 확인합니다.

[안전 주의]
교육용 모의 데이터에만 사용하며 실제 시스템·계정·장비에는 실행하지 않습니다.
