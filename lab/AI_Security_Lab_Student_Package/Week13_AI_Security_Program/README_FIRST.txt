제13장 공식 실습 | Week13 | 보안 AX와 AI 보안체계 종합 설계 프로젝트

[이 실습을 하는 이유]
- 왜 필요한가: 실제 조직의 AI 보안은 공격 하나, 통제 하나로 끝나지 않습니다. 장별 결과를 하나의 시스템과 식별자 흐름으로 묶어야 경영진에게 무엇을 결정해야 하는지 설명할 수 있습니다.
- 답할 질문: 가장 중요한 위험 하나가 어느 통제로 줄고, 실패하면 어떤 경보가 울리며, 누가 어떤 증거로 재개를 승인하는가?
- 얻는 것: 기술 결과를 승인·보류·추가 투자 같은 경영 판단으로 바꿔 보고하는 능력과 팀 단위 사고 대응 결정 경험.
- 그림으로 보기: 실습가이드(v1.8)의 Week13 첫 쪽 ‘실습 흐름도’

[사용 환경]
- Word, PowerPoint, 앞 주차 결과 파일, 기본 환경 .venv(hash_evidence.py와 변형 조건 재실행)
- 팀 프로젝트(2~4명, 교재 13.8절)

[진행 일정] 한 주에 몰아서 하지 않고 11주차부터 세 번에 나눠 진행합니다.
- 11주차(제11장 수업 주): 팀 구성, 대상 시스템과 업무 범위·제외 범위 확정, 현재–목표 상태 초안
- 12주차(제12장 수업 주): 중간 점검. 통합 증적 색인과 7계층 점검표 초안, 위험 상위 3개를 교수자에게 보여 주고 피드백을 받습니다.
- 13주차: 최종 보고서·발표 자료·증적 묶음 제출과 발표
- 진행 상황은 report/milestones_template.csv를 팀명_milestones.csv로 복사해 주차마다 갱신합니다.

[기본 주제와 범위]
- 처음 하는 팀은 report/default_topic_brief.txt의 기본 주제 "학사 상담 RAG 에이전트"(Week01 상담 챗봇 + Week07 에이전트 도구)로 시작합니다.
  Week01·02·04·11·12 산출물의 식별자(A·TB·TS·REQ·RISK·C-*)를 그대로 이어 쓰면 됩니다.
- 고위험 시나리오는 2인 팀 3개, 3~4인 팀 4~5개입니다.
- 새 시스템이나 새 코드를 만들지 않습니다. Week03~10 결과 파일이 통제 전후 증거이고, 설정값 하나만 바꾼 재실행 1~2회를 변형 조건 재시험으로 더합니다.
- 교재 표 13-17의 수치는 기록 형식을 보여 주는 예입니다. 대응 시간처럼 패키지로 잴 수 없는 값은 테이블톱 기록으로 대신하거나 "측정 안 함"으로 적습니다.
- 다른 주제를 고르려면 11주차에 증거로 쓸 앞 주차 결과를 교수자에게 먼저 확인받습니다.

[준비 파일]
   - report/default_topic_brief.txt (기본 주제와 범위 정하기)
   - report/fill_order_guide.csv (채우기 순서표: 무엇을, 어느 앞 주차 파일에서, 어떤 순서로)
   - report/project_charter_template.txt (프로젝트 헌장)
   - report/milestones_template.csv (주차별 마일스톤)
   - report/current_target_state_template.csv (현재–목표 상태와 격차)
   - report/security_architecture_checklist.csv (교재 그림 13-5의 7계층 참조 아키텍처 점검)
   - report/integrated_evidence_index_template.csv (통합 증적 색인)
   - report/retest_record_template.csv (통제 전후·변형 조건 시험 비교, 교재 표 13-17 형식)
   - report/management_dashboard_template.csv (경영 보고 지표: KPI·KRI·KCI, 교재 13.6절)
   - report/implementation_roadmap_template.csv (단계별 이행 계획)
   - report/tabletop_record_template.csv (30분 테이블톱 결정 기록)
   - report/final_project_rubric.csv, report/final_submission_checklist.txt
   - hash_evidence.py (증적 파일의 SHA-256 기록)
   - 추적 사슬은 Week12의 traceability_chain(자기 제출본)을 이어서 고칩니다.
   - 템플릿의 '예시)' 행은 작성 방법을 보여 주는 예이므로 지우고 작성합니다.

[수행 순서] (자세한 순서와 가져올 파일은 report/fill_order_guide.csv)
1. (11주차) 기본 주제 안내를 읽고 프로젝트 헌장·현재–목표 상태를 작성하며, 마일스톤에 담당자를 적습니다(순서표 1~3).
2. (12주차) Week12 추적 사슬을 범위의 시나리오마다 한 행으로 갱신하고, 빠진 요구사항·위험 ID는 Week04·11 파일에 추가합니다(순서표 4).
3. (12주차) 앞 주차 결과를 evidence 폴더에 모아 python hash_evidence.py evidence 로 해시를 기록하고, 통합 증적 색인과 7계층 점검표 초안을 만들어 중간 점검을 받습니다(순서표 5~6).
4. (13주차) 시나리오마다 통제 전·방어 후·변형 조건 결과를 시험 비교표에 옮기고, 지표와 로드맵을 작성합니다(순서표 7~9).
5. (13주차) 30분 테이블톱을 진행해 결정 기록을 남깁니다(순서표 10).
6. (13주차) 결정 요청(승인·보류·추가 투자)을 맨 앞에 둔 보고서·발표 자료를 만들고, 문제-설계-실험-결과-남는 위험-결정 요청 순서로 발표합니다(순서표 11).
7. 체크리스트·루브릭으로 최종 점검하고, 다른 팀이 자료만 보고 재현할 수 있는지 상호 검토합니다(순서표 12).

[실행 또는 작성 방법]
- report 폴더의 템플릿을 팀명_ 이름으로 복사해 작성합니다. 작성한 CSV·TXT와 evidence_hashes.csv는 보고서 부록과 팀명_evidence.zip에 넣습니다.
- hash_evidence.py는 기본 환경(.venv)에서 실행합니다. Python을 쓰지 않는 팀은 명령 프롬프트에서 certutil -hashfile 파일명 SHA256 으로 확인해도 됩니다.

[정상 완료 시 제출 파일]
   - 팀명_milestones.csv
   - 팀명_final_report.pdf
   - 팀명_final_slides.pdf
   - 팀명_evidence.zip

[제출 점검]
패키지 최상위 폴더에서 다음 명령을 실행합니다.
python common\submission_check.py Week13_AI_Security_Program
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.

[대표 오류]
- 제출 파일 없음: 팀명_final_report.pdf 등 파일명 형식을 확인합니다.
- ZIP 오류: evidence.zip 안에 파일이 들어 있는지 확인합니다.
- 추적 실패: 증적 색인의 파일명과 zip 안의 실제 파일명이 같은지, evidence_hashes.csv의 해시와 색인의 무결성 확인 값이 같은지 확인합니다.
- 증거 부족: 시나리오마다 앞 주차 결과 파일이 하나 이상 연결되었는지 확인합니다. 연결할 결과가 없는 시나리오는 범위에서 빼거나 교수자와 상의합니다.
- 예시 행 남음: 템플릿의 '예시)' 행을 지웠는지 확인합니다.

[안전 주의]
교육용 모의 데이터에만 사용하며 실제 시스템·계정·장비에는 실행하지 않습니다.
