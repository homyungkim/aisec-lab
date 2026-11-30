제2장 공식 실습 | Week02 | 교육용 ATLAS 기반 위협 시나리오

[사용 환경]
- 무코드 또는 .venv

[준비 파일]
   - data/atlas_cards.csv
   - report/threat_chain_template.csv

[수행 순서]
1. atlas_cards.csv를 열어 카드 14장의 의미를 읽습니다. 카드마다 ATLAS 공식 전술·기법 ID가 함께 적혀 있습니다(ATLAS 2026.10 판 기준).
2. threat_chain_template.csv를 submission 폴더로 복사하고 파일명을 학번_이름_threat_chain.csv로 바꿉니다.
3. 공격자·전제조건-접근 지점-행위-영향 자산-관찰 로그-예방·탐지·대응 통제를 한 행으로 연결합니다.
   13주차 종합 프로젝트로 이어 쓰려면 대상 시스템을 Week01의 대학 상담 RAG 챗봇으로 하고, access_point·affected_asset에 Week01의 boundary_id(TB01~)·asset_id(A01~)를 함께 적습니다.
4. 서로 다른 공격자(외부 사용자·내부자·자동화 공격자 등) 기준으로 위협 사슬을 3개 이상 작성합니다. 사슬 하나에는 카드를 2장 이상 연결합니다.
5. card_id에는 교육용 카드 번호(AT-01~AT-14)를, atlas_official_id에는 카드에 적힌 공식 기법 ID(예: AML.T0051.001)를 적습니다.
   카드에 없는 기법이 필요하면 https://atlas.mitre.org/ 에서 찾아 적고, 찾지 못했으면 "확인 필요"로 적습니다.
   ATLAS는 판이 바뀌면서 기법 이름·ID가 바뀌거나 없어지기도 합니다. 보고서에 기준 판(예: ATLAS 2026.10)과 확인 날짜를 함께 적습니다.
6. 사슬마다 observable_log(남는 흔적)와 예방·탐지·대응 통제를 적고, 탐지가 어려운 단계(예: 정찰)를 한 곳 이상 표시합니다.

[실행 또는 작성 방법]
- CSV 템플릿을 복사해 작성합니다.

[정상 완료 시 제출 파일]
   - 학번_이름_threat_chain.csv

[제출 점검]
패키지 최상위 폴더에서 다음 명령을 실행합니다.
python common\submission_check.py Week02_ATLAS_Threat_Model
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.

[대표 오류]
- 제출 파일 없음: threat_chain_template.csv를 submission 폴더로 복사했는지 확인합니다.
- 파일명 오류: `학번_이름_threat_chain.csv` 형식을 확인합니다.
- 필수 열 오류: scenario_id부터 respond까지의 열 이름과 순서를 원본과 동일하게 유지합니다.
- 작성량 부족: 서로 다른 공격자를 기준으로 위협 사슬 3개 이상을 작성했는지 확인합니다.
- CSV 인코딩 오류: UTF-8 CSV로 저장하고 쉼표·따옴표·줄바꿈이 깨지지 않는지 확인합니다.
- 제출 검사 실패: 패키지 최상위 폴더에서 `python common\submission_check.py Week02_ATLAS_Threat_Model`을 실행했는지 확인합니다.

[안전 주의]
교육용 모의 데이터에만 사용하며 실제 시스템·계정·장비에는 실행하지 않습니다.
