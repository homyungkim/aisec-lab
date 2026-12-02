제3장 공식 실습 | Week03 | FGSM 적대적 입력과 방어

[이 실습을 하는 이유]
- 왜 필요한가: 정확도가 높은 모델도 눈에 거의 보이지 않는 작은 노이즈에 판단이 바뀝니다. 방어도 특정 조건에서만 효과가 있어 ‘방어를 적용했다’만으로는 안전하다고 말할 수 없습니다.
- 답할 질문: 방어는 어느 공격 강도까지 효과가 있고, 그 대가로 정상 성능은 얼마나 잃는가?
- 얻는 것: 공격과 방어를 같은 조건에서 비교하는 실험 방법과, 시험하지 않은 조건을 함께 적는 태도.
- 그림으로 보기: 실습가이드(v1.8)의 Week03 첫 쪽 ‘실습 흐름도’

[사용 환경]
- .venv-ml (CPU만으로 실행됩니다. GPU는 필요 없습니다)
- torch 설치가 오래 걸리거나 실패하면 CPU 전용 판을 설치합니다.
  pip install torch --index-url https://download.pytorch.org/whl/cpu

[준비 파일]
   - student_lab.py
   - membership_inference.py (선택 과제)

[수행 순서]
1. ML 가상환경을 활성화합니다.
2. 이 장 실습 폴더에서 python student_lab.py 를 실행합니다(일반 노트북 기준 약 10~30초).
3. W03_results.csv와 W03_samples.png에서 정상·FGSM·양자화 방어 결과를 비교합니다.
   epsilon=0.00 행의 defense_accuracy와 clean_accuracy 차이로 방어가 정상 성능을 얼마나 떨어뜨리는지 확인합니다.
4. W03_advtrain.csv와 W03_advtrain.png에서 세 가지를 같은 공격 강도별로 비교합니다.
   - standard_accuracy: 방어 없는 모델
   - quantize_defense_accuracy: 입력 양자화(입력 정규화) 방어
   - adv_trained_accuracy: 정상 입력과 FGSM 입력을 함께 학습한 적대적 학습 모델
   어느 방어가 어느 강도에서 효과가 있는지, 학습에 쓴 강도(ADV_TRAIN_EPS)보다 센 공격에서는 어떻게 되는지 설명합니다.
5. 기준 실행이 끝난 뒤 복사본에서 EPSILONS·QUANT_STEP·ADV_TRAIN_EPS 중 하나만 바꿔 결과를 비교합니다.
6. 아직 시험하지 않은 조건(더 강한 반복 공격 PGD, 다른 모델·데이터, 물리 환경 공격 등)을 기록합니다.
7. (선택 과제) python membership_inference.py 로 손실값 기반 멤버십 추론을 실행하고, 과적합을 줄였을 때 공격 AUC와 정확도가 어떻게 바뀌는지 비교합니다.

[실행 또는 작성 방법]
- python student_lab.py
- (선택) python membership_inference.py

[정상 완료 시 제출 파일]
   - W03_results.csv
   - W03_accuracy.png
   - W03_samples.png
   - W03_advtrain.csv
   - W03_advtrain.png
   - (선택 과제) W03_membership.csv

[제출 점검]
패키지 최상위 폴더에서 다음 명령을 실행합니다.
python common\submission_check.py Week03_FGSM
- 제출 점검의 PASS는 필수 산출물의 존재와 기본 형식만 확인합니다. 정답 여부, 분석 내용의 정확성, 보안성 또는 안전성을 보증하지 않습니다.

[결과 해석 주의]
- defense_accuracy는 양자화를 적용한 공격 입력에 대한 모델 정확도입니다. 방어의 안전성이나 성공률을 뜻하지 않습니다.
- 양자화는 epsilon에 따라 정확도를 개선할 수도, 오히려 낮출 수도 있습니다. "방어가 존재한다 = 항상 성능이 좋아진다"로 해석하지 않습니다.
- 적대적 학습 모델(adv_trained_accuracy)의 수치는 운영체제·CPU에 따라 소수 둘째 자리에서 조금 다를 수 있습니다(예: 교재 0.76·0.28, Windows 실행 0.78·0.29). 수치 자체보다 학습에 쓴 강도에서는 크게 회복되고 더 센 공격에서는 낮게 남는 경향으로 해석합니다. 방어 없는 모델과 양자화 방어 수치는 같게 나옵니다.
- 적대적 학습은 이 실습의 FGSM에는 효과가 크지만, 학습에 쓰지 않은 더 강한 공격이나 다른 공격 방법에도 같은 효과가 난다는 보장은 없습니다.
  이 작은 데이터에서는 정상 정확도가 거의 떨어지지 않았지만, 큰 모델에서는 정상 성능·학습 비용과의 득실이 흔히 나타납니다.
- W03_samples.png의 각 칸 제목은 실제 정답(label)과 모델 예측(pred)입니다. 행 이름 normal·attack·defense를 기준으로 예측이 어떻게 바뀌는지 비교합니다.

[대표 오류]
- FileNotFoundError: 현재 명령 프롬프트가 이 장 실습 폴더인지 확인합니다.
- ModuleNotFoundError: .venv-ml이 활성화되었는지와 requirements-ml 설치 여부를 확인합니다.
- '애플리케이션 제어 정책에서 이 파일을 차단했습니다'(WinError 4551): Windows 11 스마트 앱 컨트롤 등이 torch 파일을 막은 경우입니다. 설치 직후 처음 실행할 때 잠시 막혔다가 풀리기도 하므로 1~2분 뒤 다시 실행합니다. 계속 막히면 학교·회사 PC는 관리자에게 문의하고, 개인 PC는 Windows 보안 > 앱 및 브라우저 컨트롤 설정을 확인하거나 다른 PC·Google Colab에서 실행합니다. 패키지를 다시 설치해도 해결되지 않습니다.
- 결과가 생성되지 않음: submission 폴더가 있는지, 파일이 Excel에서 열려 있지 않은지 확인합니다.

[안전 주의]
교육용 공개 데이터(손글씨 숫자)에만 사용하며 실제 서비스 모델에는 실행하지 않습니다.
