# Week별 실행과 README 점검 (2026-11-30, AISec Lab v2027.1-rc4)

인계 문서 `docs/HANDOFF-weeks.md` 3절의 기록이다. 인계 문서는 rc3 기준이지만, 이 PC에는 rc3에 설치 창 표시만 고친 rc4가 설치되어 있다. 실습 이미지와 aisec 명령은 rc3과 같다.
명령은 'AISec Lab 터미널'(배포판 aisec-lab, `~/aisec-lab` = `%USERPROFILE%\AISecLab`)에서 README_FIRST.txt를 그대로 따라 하되, 경로의 `\`만 `/`로 바꿔 실행했다.

## 요약

- 실행형 Week 7개(03·05·06·07·08·09·10)와 보조 스크립트가 모두 오류 없이 끝났다. 가장 오래 걸린 것은 Week03 `student_lab.py`로 9.5~10.3초다.
- `python common/00_environment_check.py`와 `--ml`은 둘 다 "모든 필수 항목이 PASS"다.
- `python common/submission_check.py WeekNN`은 `/`로 바꾸면 모두 동작한다.
  - 실행형 Week는 student_lab.py를 실행한 뒤 PASS가 나온다.
  - 작성형 Week와 Week07은 학생 파일이 아직 없어서 FAIL이 나오는데, 이것이 맞는 결과다.
- 막히는 곳은 모두 **Windows 전용 줄**이다. README 13개 모두에 `python common\submission_check.py …`가 있다.
  - 이 줄을 그대로 치면 bash가 `\`를 지워 `commonsubmission_check.py`를 찾다가 실패한다.
  - 나머지는 `.venv` 활성화, `pip install`, `certutil`이다. AISec Lab에서는 필요 없거나 다른 명령으로 바꿔야 한다.
- `aisec submit NN`이 제출 검사(submission_check)와 zip 만들기를 함께 한다. 실습가이드 v1.7에서는 이 명령으로 안내하는 편이 간단하다.

## Week별

| Week | 실행 시간 | 오류 | 그대로 따라 하면 막히는 줄(README_FIRST.txt 줄 번호) | 막힌 곳 수 |
|---|---|---|---|---|
| 공통(패키지 최상위 README_FIRST.txt) | 환경 점검(시간은 재지 않음) | 없음 | 7·10 `C:\AI_Security_Lab` 압축 해제, 14 `cd C:\AI_Security_Lab\…`, 15·26 `py -3.11 -m venv`, 16·27 `.venv\Scripts\activate.bat`, 17~18·28~29 `pip install -r common\…`, 19·30 `python common\00_environment_check.py`, 21 `py -3.11` 대안, 45 `python common\submission_check.py` | 9 (AISec Lab에서는 설치·가상환경 단계 전체가 필요 없음) |
| 01 자산·신뢰 경계 | 작성형 | 없음 | 4 `.venv`(언급), 31·40 `python common\submission_check.py` | 2 |
| 02 ATLAS 위협 모델 | 작성형 | 없음 | 4 `.venv`(언급), 29·38 `python common\submission_check.py` | 2 |
| 03 FGSM | student_lab 9.5~10.3초, membership_inference 8.3초 | 없음 | 4 `.venv-ml`, 6 `pip install torch --index-url …`(이미 설치됨, 실행할 필요 없음), 40 `python common\submission_check.py`, 53 ".venv-ml이 활성화되었는지" 문제 해결 안내 | 4 |
| 04 LLM 아키텍처 | 작성형 | 없음 | 4 `.venv`(언급), 26·35 `python common\submission_check.py` | 2 |
| 05 프롬프트 인젝션 | 1.6초 | 없음 | 4 `.venv`, 43 `python common\submission_check.py`. `llm_track.py`는 `aisec llm setup`이 필요해 이번에는 실행하지 않음 | 2 |
| 06 RAG 중독 | 2.1~3.4초 | 없음 | 4 `.venv`, 36 `python common\submission_check.py` | 2 |
| 07 에이전트 정책 | policy_check 0.1초 | 없음 | 4 `.venv`, 40 `python common\submission_check.py`. 템플릿을 고치지 않고 제출 검사를 하면 "템플릿 원본과 내용이 같음" FAIL이 나온다(의도된 동작) | 2 |
| 08 로그·사고 대응 | 1.7~1.8초 | 없음 | 4 `.venv`, 40 `python common\submission_check.py` | 2 |
| 09 교차 모달 상태 | 1.9초 | 없음 | 4 `.venv`, 47 `python common\submission_check.py` | 2 |
| 10 로봇 인터록 | student_lab 1.8초, verify_log 0.1초, drone_geofence 0.8초 | 없음 | 4 `.venv`, 51 `python common\submission_check.py` | 2 |
| 11 위험 평가 | 작성형 | 없음 | 25 `python common\submission_check.py` | 1 |
| 12 거버넌스·표준 | 작성형 | 없음 | 26 `python common\submission_check.py` | 1 |
| 13 보안 프로그램 | hash_evidence 0.1초 | 없음 | 4·49 `.venv`, 49 `certutil -hashfile 파일명 SHA256`(Windows 전용, AISec Lab에서는 `sha256sum 파일명`), 59 `python common\submission_check.py` | 3 |

## 실습가이드 v1.7에 반영할 점(제안)

1. 공통 준비(압축 해제, `py -3.11 -m venv`, `activate.bat`, `pip install`)는 "AISec Lab을 쓰면 하지 않는다"로 묶는다. 직접 설치(방법 B) 학생에게만 남긴다.
2. 제출 검사는 `aisec submit NN` 한 줄로 안내한다. 직접 실행할 때는 `python common/submission_check.py WeekNN`(슬래시)이라고 쓴다.
3. Week03 문제 해결의 ".venv-ml 활성화" 항목은 AISec Lab에서는 해당이 없다고 적는다(torch는 이미 들어 있음).
4. Week13의 `certutil`에는 `sha256sum` 대안을 함께 적는다.
5. 터미널 창이 좁으면 pandas 표가 줄바꿈되어 읽기 어렵다(Week05·08·09·10). 터미널을 최대화하라고 안내하거나, 같은 내용이 담긴 `submission/*.csv`를 Excel로 보라고 안내한다.
