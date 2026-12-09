AI 보안의 이해와 실제 - 학생용 13장 1:1 실습 패키지

[권장 환경]
- Windows 10/11 64비트
- Python 3.11.x 권장
- RAM 8GB 이상, GPU 불필요
- 압축 해제 위치: C:\AI_Security_Lab\AI_Security_Lab_Student_Package

[처음 한 번만 수행]
1. ZIP을 C:\AI_Security_Lab에 압축 해제합니다.
2. 명령 프롬프트(cmd)를 엽니다.
3. 다음 명령을 한 줄씩 실행합니다.

cd C:\AI_Security_Lab\AI_Security_Lab_Student_Package
py -3.11 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r common\requirements-base.txt
python common\00_environment_check.py

- py -3.11이 실행되지 않으면 python -m venv .venv를 사용합니다.
- Python 3.12 이상은 해당 PC에서 환경 점검과 대상 실습의 기준 실행이 모두 정상일 때 사용할 수 있습니다. 설치·실행 문제가 있으면 Python 3.11.x를 사용합니다.
- 환경 점검이 FAIL로 끝나면 실습을 시작하지 말고 표시된 항목을 먼저 해결합니다.

[3주차 전용 ML 환경]
py -3.11 -m venv .venv-ml
.venv-ml\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r common\requirements-ml.txt
python common\00_environment_check.py --ml

[선택 과제에 필요한 추가 환경]
- Week05 실제 LLM 트랙(llm_track.py): Ollama와 소형 공개 모델 1개(RAM 8GB 이상). 기본 실습에는 필요 없습니다.
- Week03 멤버십 추론(membership_inference.py): 3주차 ML 환경(.venv-ml)을 그대로 씁니다.
- Week10 드론 판정(drone_geofence.py): 기본 환경(.venv)을 그대로 씁니다.
- Week09·Week10 확장 과제(ext_scene_guard.py, ext_llm_gate.py): 기본 환경(.venv)을 그대로 씁니다.

[매주 수행]
1. 패키지 최상위 폴더에서 가상환경을 활성화합니다.
2. 해당 장 실습 폴더의 README_FIRST.txt를 처음부터 끝까지 읽습니다.
3. 실행형 Lab은 해당 장 실습 폴더로 이동한 뒤 python student_lab.py를 실행합니다.
   작성형 Lab은 report(또는 config) 템플릿을 submission 폴더에 복사하고, 파일명에서 _template을 빼고 학번_이름_을 붙입니다.
   예: asset_register_template.csv → 20261234_홍길동_asset_register.csv
4. 결과는 submission 폴더에서 확인합니다.
5. 패키지 최상위 폴더에서 다음 형식으로 제출물을 점검합니다.
   python common\submission_check.py Week05_Prompt_Injection
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.

[중요]
- data와 config의 원본 파일은 먼저 복사해 보관합니다.
- CSV를 Excel에서 저장하면 인코딩·날짜·TRUE/FALSE 값이 바뀔 수 있으므로 주의합니다.
- 학생용 패키지에는 정답 결과가 포함되지 않습니다.
- 실제 서비스·학교 운영 시스템·타인의 계정·실제 차량·로봇·설비에는 공격성 입력이나 코드를 사용하지 않습니다.


중요: 폴더명의 Week01~Week13 번호는 교재의 제1장~제13장 번호와 동일합니다(교재 부록 D, 표 D-1). 중간·기말평가는 이 패키지에 포함하지 않습니다.
