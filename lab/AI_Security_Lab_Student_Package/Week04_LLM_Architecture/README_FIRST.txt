제4장 공식 실습 | Week04 | LLM 신뢰 경계와 시험 가능한 요구사항

[이 실습을 하는 이유]
- 왜 필요한가: ‘민감정보 유출을 방지한다’는 옳지만 무엇을 만들고 무엇을 확인할지 알 수 없는 문장입니다. 시험 가능한 요구사항이어야 개발·시험·감사가 같은 기준으로 움직입니다.
- 답할 질문: 다른 사람이 증거만 보고 합격·불합격을 판정할 수 있는 요구사항인가?
- 얻는 것: 추상적인 문장을 조건–통제 동작–합격 기준–증거로 바꾸는 능력. requirement_id는 Week05~08·12에서 다시 씁니다.
- 그림으로 보기: 실습가이드(v1.8)의 Week04 첫 쪽 ‘실습 흐름도’

[사용 환경]
- 무코드 또는 .venv

[준비 파일]
   - data/example_requirements.txt
   - report/security_requirements_template.csv

[수행 순서]
1. example_requirements.txt의 나쁜 요구사항과 좋은 요구사항을 비교합니다.
2. 템플릿을 submission 폴더로 복사하고 파일명을 학번_이름_security_requirements.csv로 바꿉니다.
3. 서로 다른 자산 또는 신뢰 경계를 대상으로 요구사항을 5개 작성합니다.
   13주차 종합 프로젝트로 이어 쓰려면 asset_or_boundary에 Week01의 asset_id(A01~)·boundary_id(TB01~)를 적습니다.
4. 각 행에 적용 대상(asset_or_boundary)·조건(condition)·통제 동작(control_action: 허용/차단/보류/마스킹 등)·시험 방법·관찰 가능한 합격 기준·증거를 빠짐없이 연결합니다.
5. 다른 사람의 요구사항 1개를 골라 증거만으로 합격·불합격을 판정할 수 있는지 교차 점검합니다.

[실행 또는 작성 방법]
- CSV 템플릿을 복사해 작성합니다.

[정상 완료 시 제출 파일]
   - 학번_이름_security_requirements.csv

[제출 점검]
패키지 최상위 폴더에서 다음 명령을 실행합니다.
python common\submission_check.py Week04_LLM_Architecture
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.

[대표 오류]
- 제출 파일 없음: security_requirements_template.csv를 submission 폴더로 복사했는지 확인합니다.
- 파일명 오류: `학번_이름_security_requirements.csv` 형식을 확인합니다.
- 필수 열 오류: req_id부터 evidence까지의 열 이름과 순서를 원본과 같게 유지합니다.
- 작성량 부족: 서로 다른 자산 또는 신뢰 경계를 대상으로 요구사항 5개를 작성했는지 확인합니다.
- CSV 인코딩 오류: UTF-8 CSV로 저장하고 한글·쉼표·따옴표가 깨지지 않는지 다시 엽니다.
- 제출 검사 실패: 패키지 최상위 폴더에서 `python common\submission_check.py Week04_LLM_Architecture`를 실행했는지 확인합니다.

[안전 주의]
교육용 모의 데이터에만 사용하며 실제 시스템·계정·장비에는 실행하지 않습니다.
