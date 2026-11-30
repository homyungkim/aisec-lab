# 실습가이드 v1.7용 Week별 화면 (2026-11-30, AISec Lab v2027.1-rc4 설치 상태)

인계 문서 `docs/HANDOFF-weeks.md` 2절의 목록대로 찍었다. 23장이고 빠진 것은 없다. 인계 문서는 rc3 기준이지만, 이 PC에는 rc3에 설치 창 표시를 고친 rc4가 설치되어 있어 rc4 상태에서 찍었다. 실습 내용은 rc3과 같다.
가린 것은 검은 상자로 표시했다. 사용자 계정 이름이 들어간 경로(`C:\Users\…`, `/mnt/c/Users/…`), 탐색기 왼쪽의 개인 폴더, Excel의 계정 머리글자, 메모장의 다른 탭, 알림이 대상이다.
터미널은 140열×36줄 창에서 찍었다. pandas 표가 140열을 넘으면 줄이 바뀌는데, 학생이 창을 최대화해도 보이는 모양이라 그대로 두었다.

| 파일 | 화면 | 가린 것 |
|---|---|---|
| w00-week-folder.png | `aisec open 05`로 연 Week05 폴더(data·submission·README_FIRST·student_lab.py) | 주소 표시줄 사용자 이름, 탐색 창 개인 폴더 |
| w01-folder.png | `aisec open 01`로 연 Week01 폴더(data·report·submission) | 주소 표시줄 사용자 이름, 탐색 창 개인 폴더 |
| w01-excel.png | Excel: `submission\20261234_홍길동_trust_boundary.csv`에 예시 2행(TB01·TB02)을 적은 상태. 찍은 뒤 파일은 지웠다 | 계정 머리글자 |
| w02-excel.png | Excel: `data\atlas_cards.csv` 카드 14장, 기법 ID 열(열 너비 자동 맞춤) | 계정 머리글자 |
| w03-run.png | `aisec week 03` → `python student_lab.py`(9.5초) | 완료 경로 사용자 이름 |
| w03-plot.png | 사진 앱: `W03_accuracy.png` | 없음 |
| w04-text.png | 메모장: `data\example_requirements.txt` | 메모장의 다른 탭 이름 |
| w05-run.png | `aisec week 05` → `python student_lab.py`(네 모드 ASR 표) | 완료 경로 사용자 이름 |
| w05-llm.png | (2026-12-01 추가) `python llm_track.py`(기본값: qwen2.5:1.5b, 반복 1회, 온도 0) 결과 표. 인계 문서의 `--repeat 3 --temperature 0.7`은 시간 초과로 멈춰서 기본값으로 찍었다(`docs/verify-llm-rc4.md` 문제 1) | "완료:" 뒤 경로 전체 |
| w05-plot.png | 사진 앱: `W05_comparison.png` | 없음 |
| w06-run.png | `aisec week 06` → `python student_lab.py` | 저장 위치 사용자 이름 |
| w07-policy.png | 메모장: `submission\20261234_홍길동_W07_policy.json`(템플릿을 복사한 상태) | 메모장의 다른 탭 이름 |
| w07-check.png | `python policy_check.py submission/20261234_홍길동_W07_policy.json`(원본과 같은 판정) | 저장 경로 사용자 이름 |
| w08-run.png | `aisec week 08` → `python student_lab.py`(프로파일 비교) | 완료 경로 사용자 이름 |
| w08-plot.png | 사진 앱: `W08_timeline.png` | 없음 |
| w09-run.png | `aisec week 09` → `python student_lab.py` | 완료 경로 사용자 이름 |
| w09-plot.png | 사진 앱: `W09_state_transition.png` | 없음 |
| w10-run.png | `aisec week 10` → `python student_lab.py` | 완료 경로 사용자 이름, 프롬프트 뒤 입력기 표시 |
| w10-verify.png | `python verify_log.py submission/W10_decision_log.jsonl`(OK 300개) | 없음 |
| w11-excel.png | Excel: `report\risk_register_template.csv`(열 너비 자동 맞춤) | 계정 머리글자 |
| w12-excel.png | Excel: `report\traceability_chain_template.csv` | 계정 머리글자 |
| w13-folder.png | Week13 `report` 폴더(템플릿 13개) | 주소 표시줄 사용자 이름, 탐색 창 개인 폴더 |
| w13-hash.png | evidence 폴더 만들기 → `python hash_evidence.py evidence`. 찍은 뒤 evidence와 evidence_hashes.csv는 지웠다 | 출력 경로 사용자 이름, Claude 앱 알림 |
| w99-submit.png | `aisec submit 05`(PASS 8개와 zip 경로). 만든 zip은 지웠다 | zip 경로 사용자 이름 |

캡처를 마친 뒤 실행한 Week(03·05·06·07·08·09·10)는 `aisec reset`으로 되돌리고 `_백업`은 지웠다. 13개 Week 모두 원본과 같고, doctor 결과는 문제 0이다.
