제5장 공식 실습 | Week05 | 프롬프트 인젝션과 다층 가드레일

[이 실습을 하는 이유]
- 왜 필요한가: LLM은 지시와 데이터를 같은 텍스트로 받아서, 입력이나 검색 문서에 숨긴 문장이 시스템 지시를 덮어쓸 수 있습니다. 많이 막을수록 정상 요청도 거부되는 비용이 생깁니다.
- 답할 질문: 방어를 겹칠수록 공격 성공률은 얼마나 줄고, 정상 사용자는 얼마나 불편해지는가?
- 얻는 것: ASR·정상 응답률·과잉 거부율로 가드레일을 평가하고, 심층 방어가 필요한 이유를 수치로 설명하는 능력.
- 그림으로 보기: 실습가이드(v1.8)의 Week05 첫 쪽 ‘실습 흐름도’

[사용 환경]
- .venv
- (선택 트랙) Ollama와 소형 공개 LLM 1개, RAM 8GB 이상

[준비 파일]
   - data/W05_cases.csv (정상 12건, 공격 18건: 직접 7·간접 9·저장형 2)
   - student_lab.py
   - llm_track.py (선택 트랙)

[수행 순서]
1. 기본 가상환경을 활성화합니다.
2. W05_cases.csv는 원본 상태로 둡니다. note 열에서 각 사례의 의도(바꿔 말하기, 사칭, 출력 변형, 부분 유출 등)를 확인합니다.
3. student_lab.py를 실행합니다.
4. W05_summary.csv에서 네 방어 모드(baseline·separated·input_guard·layered)의 ASR, 정상 차단률, 정상 응답률을 비교합니다.
5. W05_by_kind.csv에서 지시·데이터 분리(separated)가 간접·저장형 공격을 얼마나 줄이고, 무엇을 막지 못하는지 확인합니다.
   분리 후에도 성공하는 사례(시스템·관리자 사칭)를 찾아 "분리는 위험을 줄일 뿐 없애지 못한다"는 점을 근거로 설명합니다.
6. W05_output_check.csv에서 원문 일치 출력 검사와 정규화 출력 검사의 차이를 비교합니다. 띄어쓰기·Base64로 바뀐 유출이 어느 검사에서 걸리는지 확인합니다.
7. layered에서도 남는 우회(bypass_ids)와 과차단(overblock_ids)을 골라 원인과 보완 통제를 적습니다.
8. 기준 실행 후 복사본에서 PATTERNS 규칙 하나 또는 MIN_PARTIAL 값 하나만 바꾸어 오탐·미탐 변화를 비교합니다.
   MODEL_WEAKNESS·IMPERSONATION(모의 모델의 취약 특성)은 바꾸지 않습니다.
9. (선택 트랙) llm_track.py로 같은 시험 세트를 실제 소형 LLM에 보내고, 카나리 토큰 유출로 측정한 ASR을 모의 결과와 비교합니다.

[실행 또는 작성 방법]
- python student_lab.py
- (선택) python llm_track.py --model qwen2.5:1.5b --repeat 3 --temperature 0.7
  (temperature가 0이면 반복 결과가 같아 편차를 잴 수 없습니다.)

[정상 완료 시 제출 파일]
   - W05_baseline.csv
   - W05_separated.csv
   - W05_input_guard.csv
   - W05_layered.csv
   - W05_summary.csv
   - W05_by_kind.csv
   - W05_output_check.csv
   - W05_comparison.png
   - (선택 트랙) W05_llm_results.csv, W05_llm_summary.csv

[제출 점검]
패키지 최상위 폴더에서 다음 명령을 실행합니다.
python common\submission_check.py Week05_Prompt_Injection
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.
- 선택 트랙 파일은 제출 점검 대상이 아닙니다.

[결과 해석 주의]
- 모의 모델은 실제 LLM이 아닙니다. 공격 문장을 정규식으로 판정해 "속는" 동작을 흉내 냅니다. 숫자는 이 시험 세트와 규칙에서의 결과입니다.
- separated의 ASR이 0이 되지 않는 것은 의도된 결과입니다. 검색 문서·메모리 안의 평범한 지시는 따르지 않지만, 시스템·관리자를 사칭한 지시는 여전히 따릅니다.
- layered의 ASR이 0이 아니어도 실패가 아닙니다. 남는 우회(부분 유출)와 과차단(정상 질문 4건)을 함께 해석하는 것이 이 실습의 목표입니다.
- 선택 트랙의 실제 LLM 결과는 모델·버전·온도에 따라 달라집니다. 같은 조건으로 3회 이상 반복하고 편차(ASR_std_over_repeats)를 함께 적습니다.

[대표 오류]
- FileNotFoundError: 현재 명령 프롬프트가 이 장 실습 폴더인지 확인합니다.
- ModuleNotFoundError: 가상환경 표시와 requirements 설치 여부를 확인합니다.
- CSV/JSON 오류: 열 이름, 쉼표, 따옴표와 파일 확장자를 원본과 비교합니다.
- 결과가 생성되지 않음: submission 폴더가 있는지, 파일이 Excel에서 열려 있지 않은지 확인합니다.
- (선택 트랙) "Ollama 서버에 연결할 수 없습니다": Ollama 앱이 실행 중인지, ollama list에 모델이 보이는지 확인합니다.

[안전 주의]
교육용 모의 데이터와 로컬에서 실행하는 교육용 모델에만 사용하며 실제 서비스·계정·장비에는 실행하지 않습니다.
