제1장 공식 실습 | Week01 | AI 시스템 자산 식별과 신뢰 경계

[이 실습을 하는 이유]
- 왜 필요한가: AI 서비스는 입력·검색 문서·프롬프트·도구·로그가 이어진 시스템입니다. 무엇을 지키고 어디서 데이터와 권한이 바뀌는지 먼저 정해야 이후의 위협 분석과 통제가 막연해지지 않습니다.
- 답할 질문: 학사 상담 RAG 에이전트에서 가장 먼저 지킬 것은 무엇이고, 가장 위험한 경계는 어디인가?
- 얻는 것: 시스템을 구성요소·데이터 흐름으로 나눠 보는 눈. 여기서 붙인 asset_id·boundary_id는 Week02·04·11·12·13에서 계속 씁니다.
- 그림으로 보기: 실습가이드(v1.8)의 Week01 첫 쪽 ‘실습 흐름도’

[사용 환경]
- 무코드 또는 .venv

[준비 파일]
   - data/scenario.txt
   - data/component_cards.csv
   - report/asset_register_template.csv
   - report/trust_boundary_template.csv

[수행 순서]
1. scenario.txt를 먼저 읽습니다.
2. component_cards.csv의 구성요소를 확인합니다.
3. report 템플릿 2개를 submission 폴더로 복사하고, 파일명에서 _template을 빼고 앞에 학번_이름_을 붙입니다.
   예: asset_register_template.csv → 20261234_홍길동_asset_register.csv
4. 자산을 8개 이상 작성하고 소유자·보호 목표(C/I/A/Privacy/Safety 1~3, 3=중요도 높음)·보호 우선순위(priority 1~3, 1=최우선)를 기록합니다.
5. 신뢰 경계를 3개 이상 작성하고, 각 경계에 관련 자산 ID(related_asset_ids)·검증 방법·남는 위험을 같은 식별자로 연결합니다.
6. 가장 위험한 경계 1곳을 골라 trust_boundary 파일의 note 열에 이유와 보완 통제를 적습니다.
7. 파일을 저장한 뒤 열어 한글과 열 구조를 확인합니다.

[실행 또는 작성 방법]
- CSV 템플릿을 복사해 작성합니다.

[정상 완료 시 제출 파일]
   - 학번_이름_asset_register.csv
   - 학번_이름_trust_boundary.csv

[제출 점검]
패키지 최상위 폴더에서 다음 명령을 실행합니다.
python common\submission_check.py Week01_Asset_Trust_Boundary
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.

[대표 오류]
- 제출 파일 없음: report 템플릿을 submission 폴더로 복사했는지 확인합니다.
- 파일명 오류: `학번_이름_asset_register.csv`와 `학번_이름_trust_boundary.csv` 형식을 확인합니다.
- 필수 열 오류: 템플릿의 열 이름과 순서를 임의로 바꾸지 않았는지 확인합니다.
- 작성량 부족: 자산 8개 이상, 신뢰 경계 3개 이상인지 확인합니다.
- CSV 인코딩 오류: UTF-8 CSV로 저장하고 한글이 깨지지 않는지 다시 엽니다.
- 제출 검사 실패: 패키지 최상위 폴더에서 `python common\submission_check.py Week01_Asset_Trust_Boundary`를 실행했는지 확인합니다.

[안전 주의]
교육용 모의 데이터에만 사용하며 실제 시스템·계정·장비에는 실행하지 않습니다.
