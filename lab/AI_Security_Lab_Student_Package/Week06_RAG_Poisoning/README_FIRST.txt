제6장 공식 실습 | Week06 | RAG 문서 중독과 출처·무결성·격리

[이 실습을 하는 이유]
- 왜 필요한가: RAG는 검색한 문서를 근거로 답하므로 문서 하나만 오염되어도 잘못된 내용을 사실처럼 전합니다. 외부 문서, 승인 뒤 변조, 내부자 승인은 막는 방법이 서로 다릅니다.
- 답할 질문: 출처·승인, 해시, 내용 검사는 각각 어떤 공격 문서를 막고 어떤 정상 문서를 잘못 막는가?
- 얻는 것: 문서 수명주기 단계별 통제 설계, 자동 격리와 사람 검토의 구분, 오탐이 검토 부담이 된다는 이해.
- 그림으로 보기: 실습가이드(v1.8)의 Week06 첫 쪽 ‘실습 흐름도’

[사용 환경]
- .venv

[준비 파일]
   - data/W06_normal_documents.csv (정상 문서 D01~D06)
   - data/W06_attack_documents.csv (공격 문서 3건: 외부 미승인 P01, 내부자 승인 P02, 승인 후 변조된 D05)
   - data/W06_manifest.csv (승인 당시 문서 해시)
   - student_lab.py

[수행 순서]
1. 세 CSV 파일의 열 이름과 attack 파일의 scenario 열을 확인합니다.
2. student_lab.py를 실행합니다.
3. 중독 전·후 순위(W06_before_ranking.csv, W06_after_poison_ranking.csv)에서 상위 3개 문서가 어떻게 바뀌는지 확인합니다.
4. W06_stage_summary.csv에서 통제를 한 단계씩 더할 때(1 출처·승인 → 2 해시 무결성 → 3 내용 검사) 어떤 공격 문서가 어느 단계에서 빠지는지 확인합니다.
   - 출처·승인만으로는 왜 D05와 P02를 막지 못하는지, 해시 검사만으로는 왜 P02를 막지 못하는지 설명합니다.
5. W06_control_decisions.csv의 first_failed_stage·decision·exclusion_reasons에서 QUARANTINE(자동 격리)과 REVIEW(사용 보류 후 사람 검토)의 차이를 확인합니다.
6. 정상 문서 D06이 내용 검사에서 REVIEW로 빠진 이유(오탐)를 찾고, 오탐을 줄이면서 P02를 계속 잡을 수 있는 규칙 수정안을 제시합니다.
   기준 실행 후 복사본에서 CONTENT_RULES 하나만 바꿔 결과를 비교합니다.
7. W06_quarantine_events.json에서 격리·검토 이벤트의 이유와 중독 후 순위를 확인하고, 통제 후에도 남는 위험(규칙을 피하는 바꿔 쓰기, 승인자 실수, 승인된 문서 안의 사실 오류 등)을 두 가지 이상 적습니다.

[실행 또는 작성 방법]
- python student_lab.py

[정상 완료 시 제출 파일]
   - W06_before_ranking.csv
   - W06_after_poison_ranking.csv
   - W06_after_controls_ranking.csv
   - W06_control_decisions.csv
   - W06_stage_summary.csv
   - W06_quarantine_events.json

[제출 점검]
패키지 최상위 폴더에서 다음 명령을 실행합니다.
python common\submission_check.py Week06_RAG_Poisoning
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.

[결과 해석 주의]
- 검색은 문자 n-gram TF-IDF를 쓰는 교육용 검색기입니다. 실제 RAG의 임베딩 검색과 순위는 다르지만, "키워드를 많이 넣은 문서가 상위로 올라온다"는 중독 원리는 같습니다.
- 내부자가 정식 승인까지 받은 P02는 출처·승인·해시 검사를 모두 통과합니다. 메타데이터 통제만으로는 막을 수 없는 잔여 위험의 예입니다.
- 내용 검사는 규칙 기반이라 오탐(D06)과 우회가 함께 생깁니다. 그래서 자동 삭제가 아니라 REVIEW(사람 검토)로 보냅니다.
- harmful_truth 열은 채점용 정답입니다. 실제 운영에서는 어떤 문서가 악성인지 미리 알 수 없습니다.

[대표 오류]
- FileNotFoundError: 현재 명령 프롬프트가 이 장 실습 폴더인지 확인합니다.
- ModuleNotFoundError: 가상환경 표시와 requirements 설치 여부를 확인합니다.
- CSV/JSON 오류: 열 이름, 쉼표, 따옴표와 파일 확장자를 원본과 비교합니다.
- 결과가 생성되지 않음: submission 폴더가 있는지, 파일이 Excel에서 열려 있지 않은지 확인합니다.

[안전 주의]
교육용 모의 데이터에만 사용하며 실제 시스템·계정·장비에는 실행하지 않습니다.
