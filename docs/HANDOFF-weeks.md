# 인계 2: 실습가이드 v1.7용 Week별 화면 캡처

작성 2026-11-30 · 이어받는 곳: 이 PC의 Claude Code 세션(`C:\Projects\aisec-lab`)
앞 인계(`docs/HANDOFF-capture.md`)와 같은 방식이다. 캡처 도구(`tools/capw.ps1`, `tools/termshot.ps1`, `tools/shot.sh`, `tools/mask.ps1`)를 그대로 쓴다.

## 0. 목적

교재 실습가이드(`실습가이드.docx`)를 v1.7로 고쳐 **설치 이후 Week별 실습의 정식 가이드**로 만든다.
본문 수정은 클라우드 대화가 하고, 이 세션은 **Week마다 대표 화면 1~2장**을 실제 PC(AISec Lab rc3 설치 상태)에서 찍는다.

## 1. 지켜야 할 것

- rc3가 정상 설치된 상태에서 한다(`aisec version`이 2027.1, `aisec doctor` 문제 0).
- 학생 실습 폴더를 깨끗한 상태로 시작한다: 이전 시험 결과가 남아 있으면 Week마다 `aisec reset NN`으로 처음 상태를 만든 뒤 찍는다(백업은 `_백업`으로 옮겨진다).
- 사용자 계정 이름(`homyu`), 실명, 개인 폴더, 알림은 가린다(`tools/mask.ps1`). 앞 인계와 같은 기준.
- 학번·이름이 필요한 파일명은 **`20261234_홍길동_`**을 쓴다(실습가이드의 예와 같다).
- 터미널 화면은 명령이 보이게 찍는다(프롬프트 + 명령 + 출력). 창은 약 1880×1190, 출력이 길면 세로를 늘린다.
- 결과 그림(PNG)은 Windows 사진 앱이나 탐색기 미리 보기로 연 창을 찍는다.
- 캡처는 `docs/shots/weeks/`에 저장한다. 끝나면 `docs/shots/weeks/README.md`에 파일마다 한 줄 설명과 가린 것을 적는다.

## 2. 캡처 목록 (파일명 고정)

| 파일 | Week | 화면 | 명령·조작 |
|---|---|---|---|
| w00-week-folder | 공통 | 탐색기: `%USERPROFILE%\AISecLab\Week05_Prompt_Injection` (data·submission·README_FIRST.txt·student_lab.py가 보이게) | `aisec open 05` |
| w01-folder | 01 | 탐색기: Week01 폴더(data·report·submission) | `aisec open 01` |
| w01-excel | 01 | Excel: `submission\20261234_홍길동_trust_boundary.csv`에 예시 1~2행을 적은 상태 | report의 `trust_boundary_template.csv`를 submission에 복사·이름 변경 후 Excel로 열기. 찍은 뒤 이 파일은 지운다 |
| w02-excel | 02 | Excel: `data\atlas_cards.csv` (카드 14장, 기법 ID 열이 보이게) | |
| w03-run | 03 | 터미널: `aisec week 03` → `python student_lab.py` | 앞 인계의 g12와 같아도 된다. rc3 상태로 다시 찍는다 |
| w03-plot | 03 | `submission\W03_accuracy.png`를 연 창 | |
| w04-text | 04 | 메모장: `data\example_requirements.txt` | |
| w05-run | 05 | 터미널: `aisec week 05` → `python student_lab.py` (네 모드 ASR 표) | |
| w05-plot | 05 | `submission\W05_comparison.png` | |
| w06-run | 06 | 터미널: `aisec week 06` → `python student_lab.py` | |
| w07-policy | 07 | 메모장: `submission\20261234_홍길동_W07_policy.json` (원본 템플릿을 복사한 상태) | `cp config/W07_policy_template.json submission/20261234_홍길동_W07_policy.json` 뒤 메모장으로 열기 |
| w07-check | 07 | 터미널: `python policy_check.py submission/20261234_홍길동_W07_policy.json` | 정책을 고치지 않은 상태라 원본과 같은 판정이 나오는 것이 정상 |
| w08-run | 08 | 터미널: `aisec week 08` → `python student_lab.py` (프로파일 비교) | |
| w08-plot | 08 | `submission\W08_timeline.png` | |
| w09-run | 09 | 터미널: `aisec week 09` → `python student_lab.py` | |
| w09-plot | 09 | `submission\W09_state_transition.png` | |
| w10-run | 10 | 터미널: `aisec week 10` → `python student_lab.py` | |
| w10-verify | 10 | 터미널: `python verify_log.py submission/W10_decision_log.jsonl` (OK 줄) | |
| w11-excel | 11 | Excel: `report\risk_register_template.csv` | |
| w12-excel | 12 | Excel: `report\traceability_chain_template.csv` | |
| w13-folder | 13 | 탐색기: Week13 `report` 폴더(템플릿 목록) | |
| w13-hash | 13 | 터미널: `mkdir -p evidence && cp ../Week03_FGSM/submission/W03_results.csv ../Week05_Prompt_Injection/submission/W05_summary.csv evidence/` 뒤 `python hash_evidence.py evidence` | 찍은 뒤 evidence 폴더와 evidence_hashes.csv는 지운다 |
| w99-submit | 공통 | 터미널: `aisec submit 05` (PASS와 zip 경로) | 앞 인계 g16과 같은 화면을 Week05로 |

캡처가 끝나면 학생 실습 폴더를 시험 전 상태로 돌린다(`aisec reset` 한 Week의 `_백업` 폴더는 지워도 된다).

## 3. 함께 확인할 것 (짧게 기록)

`docs/verify-weeks-rc3.md`에 Week마다 한 줄: 실행 시간, 오류 여부, README_FIRST.txt의 명령을 AISec Lab 터미널에서 그대로(경로 `\`만 `/`로 바꿔) 따라 했을 때 막히는 곳.
특히 README에 `cd C:\AI_Security_Lab\...`, `.venv\Scripts\activate.bat`, `python common\submission_check.py ...`처럼 Windows 전용인 줄이 어디 있는지 Week별로 적는다(실습가이드 v1.7 수정에 쓴다).

## 4. 마치면

- `docs/shots/weeks/`, `docs/verify-weeks-rc3.md`를 커밋하고 push한다(교수님 확인 후).
- 클라우드 대화에 돌려줄 한 줄 요약: 캡처 몇 장, 빠진 것, Week별로 막힌 곳 수.
