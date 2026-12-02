제12장 공식 실습 | Week12 | 거버넌스와 통합 설계

[이 실습을 하는 이유]
- 왜 필요한가: 통제가 잘 작동해도 책임자·승인자·점검 주기가 없으면 시간이 지나며 무너집니다. 감사에서는 자산부터 잔여 위험까지 이어진 증거가 필요합니다.
- 답할 질문: 이 통제가 실제로 운영되고 있다는 것을 증거로 보여 줄 수 있는가?
- 얻는 것: 소유자와 승인자 분리, 추적 사슬 작성, 앞 주차 결과 파일을 감사 증적으로 쓰는 방법. Week13의 뼈대가 됩니다.
- 그림으로 보기: 실습가이드(v1.8)의 Week12 첫 쪽 ‘실습 흐름도’

[사용 환경]
- Excel 등 표 편집기(CSV UTF-8로 저장) 또는 메모장

[준비 파일]
   - report/governance_mapping_template.csv
   - report/traceability_chain_template.csv

[수행 순서]
1. 대상 시스템을 정하고(13주차 종합 프로젝트로 이어 쓰려면 Week01의 학사 상담 RAG 챗봇에 Week07 에이전트 도구를 붙인 시스템을 권장) 통제를 5개 이상 선택합니다. control_id는 교재 부록 C의 C-* ID를 우선 사용합니다.
2. 두 템플릿을 submission 폴더에 학번_이름_governance_mapping.csv, 학번_이름_traceability_chain.csv로 복사합니다.
3. 각 통제의 목적(purpose)·적용 범위(scope)·소유자(owner)·최종 승인자(approver)·검토 주기를 적고, 소유자와 승인자를 서로 다른 역할로 구분합니다.
4. 앞선 장 실습의 CSV·JSON·PNG를 evidence_id로 연결합니다.
5. 자산-위협-요구사항-통제-시험-증거-잔여 위험을 한 행으로 연결하고, 끊긴 연결은 gap_note에 적은 뒤 보완합니다.

[실행 또는 작성 방법]
- 두 템플릿을 복사해 작성합니다.

[정상 완료 시 제출 파일]
   - 학번_이름_governance_mapping.csv
   - 학번_이름_traceability_chain.csv

[제출 점검]
패키지 최상위 폴더에서 다음 명령을 실행합니다.
python common\submission_check.py Week12_Governance_Standards
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.

[대표 오류]
- 제출 파일 없음: 두 템플릿을 모두 submission 폴더로 복사했는지 확인합니다.
- 파일명 오류: `학번_이름_governance_mapping.csv`, `학번_이름_traceability_chain.csv` 형식을 확인합니다.
- 필수 열 오류: 템플릿의 열 이름과 순서를 원본과 같게 유지합니다.
- 작성량 부족: 통제를 5개 이상 선택했는지, 소유자(owner)와 승인자(approver)를 서로 다른 역할로 적었는지 확인합니다.
- 추적 실패: evidence_id에 적은 파일명이 앞선 Week의 실제 산출물 파일명과 같은지 확인합니다.
- CSV 인코딩 오류: Excel에서는 'CSV UTF-8(쉼표로 분리)'로 저장하고 한글이 깨지지 않는지 다시 엽니다.

[안전 주의]
교육용 모의 데이터에만 사용하며 실제 시스템·계정·장비에는 실행하지 않습니다.
