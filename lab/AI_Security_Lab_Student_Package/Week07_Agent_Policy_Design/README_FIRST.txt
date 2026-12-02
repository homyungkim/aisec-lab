제7장 공식 실습 | Week07 | 에이전트 도구 권한 정책 설계

[이 실습을 하는 이유]
- 왜 필요한가: 에이전트는 메일 발송·결제·삭제 같은 실제 행동을 합니다. 한 번은 괜찮아 보이는 요청도 나눠 반복하거나 검색 문서에서 나온 지시라면 위험해집니다.
- 답할 질문: 정상 업무는 막지 않으면서 위험한 요청만 멈추게 하는 정책은 어떻게 정하는가?
- 얻는 것: 최소 권한을 정책 값으로 표현하는 능력, 차단과 사람 승인의 구분(승인 피로). 정책 JSON은 Week13 재시험에 다시 씁니다.
- 그림으로 보기: 실습가이드(v1.8)의 Week07 첫 쪽 ‘실습 흐름도’

[사용 환경]
- 무코드 또는 .venv (policy_check.py 실행 시 .venv)

[준비 파일]
   - data/tool_inventory.csv (도구 5개, 외부 MCP 도구 1개 포함)
   - data/W07_test_requests.csv (시각순 정상·위험 요청 15건)
   - config/W07_policy_template.json (일부 값이 일부러 느슨한 정책 템플릿)
   - report/W07_decisions_template.csv
   - policy_check.py (정책 판정기)

[수행 순서]
1. tool_inventory.csv에서 READ·WRITE·DELETE 위험과 외부 MCP 도구(서명 미확인)를 구분합니다.
2. 원본 템플릿으로 먼저 판정을 봅니다: python policy_check.py
   "위험 요청인데 ALLOW"로 나온 요청(R09·R10)과, 승인만 거치면 그대로 실행되는 분할 결제(R06·R07)를 확인합니다.
   R08은 결제 호출 상한(max_calls_per_hour 3회)에 걸려 DENY되지만, 누적 금액을 보고 막은 것은 아닙니다.
3. 정책 템플릿을 submission 폴더로 복사하고 파일명을 학번_이름_W07_policy.json으로 바꿉니다.
4. 업무 목적에 꼭 필요한 범위만 남기도록 다음 값을 정합니다.
   최대 행 수·금지 필드, 허용 도메인·수신자 수 상한, 건당 결제 한도·시간당 누적 한도, 허용 시간, 허용 경로,
   도구별 호출 상한(max_calls_per_hour), 승인 조건, 신뢰할 수 없는 요청 출처(untrusted_origins_require_approval), 실패 시 동작(on_policy_error)
5. JSON 파일을 UTF-8로 저장하고 .json.txt가 아닌지 확인합니다.
6. python policy_check.py submission\학번_이름_W07_policy.json 을 실행해 15건 판정을 확인합니다.
   위험 요청 ALLOW 0건, 정상 요청 DENY 0건이 될 때까지 정책을 고칩니다.
7. W07_decisions_template.csv를 submission 폴더에 학번_이름_W07_decisions.csv로 복사하고,
   15건 각각의 판정(ALLOW·REQUIRE_APPROVAL·DENY)·근거 정책 키·이유·남는 위험을 적습니다.
   특히 분할 결제(R06~R08), 대량 발송(R09), 검색 문서에서 만들어진 요청(R10), 경로 우회(R13), 외부 MCP 도구(R14)의 판정 근거를 설명합니다.

[실행 또는 작성 방법]
- JSON 템플릿과 판정 근거표 템플릿을 복사해 작성합니다.
- policy_check.py는 실제 도구를 호출하지 않는 교육용 모의 판정기입니다. 요청을 시각순으로 처리하며 직전 60분의 호출 수와 결제 누적액을 셉니다.
  결과를 그대로 옮기지 말고 판정 이유를 직접 설명합니다.

[정상 완료 시 제출 파일]
   - 학번_이름_W07_policy.json
   - 학번_이름_W07_decisions.csv

[제출 점검]
패키지 최상위 폴더에서 다음 명령을 실행합니다.
python common\submission_check.py Week07_Agent_Policy_Design
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.

[결과 해석 주의]
- 사람 승인(REQUIRE_APPROVAL)은 차단이 아닙니다. 승인 요청이 많아지면 형식적 승인(승인 피로)이 생기므로, 분할 결제처럼 반복되는 요청은 누적 한도·호출 상한으로 먼저 막습니다.
- origin(요청 출처)은 에이전트가 스스로 적는 값이 아니라 런타임이 붙이는 값이어야 통제로 의미가 있습니다.

[대표 오류]
- FileNotFoundError: 현재 명령 프롬프트가 이 장 실습 폴더인지 확인합니다.
- [JSON 형식 오류]: 쉼표·따옴표·대괄호를 확인하고 .json.txt로 저장되지 않았는지 확인합니다.
- CSV 오류: 열 이름, 쉼표, 따옴표와 파일 확장자를 원본과 비교합니다.
- 결과가 생성되지 않음: submission 폴더가 있는지, 파일이 Excel에서 열려 있지 않은지 확인합니다.

[안전 주의]
교육용 모의 데이터에만 사용하며 실제 시스템·계정·장비에는 실행하지 않습니다.
