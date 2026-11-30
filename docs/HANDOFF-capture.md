# 인계: rc2 설치 시험과 실습 안내서 화면 캡처

작성 2026-11-30 · 이어받는 곳: 이 PC(Windows 11, `haoming`)에서 도는 Claude Code 세션(`C:\Projects\aisec-lab`)
돌려줄 곳: 클라우드 대화(계획 문서 “AI 보안 실습실(AISec Lab) 설치형 배포 계획”). 거기서 캡처로 Word 실습 안내서를 만든다.

## 0. 배경 (먼저 읽기)

- AISec Lab = 『AI 보안의 이해와 실제』 실습 13개(Week01~13)를 전용 WSL 배포판 `aisec-lab`에서 돌리는 설치형 실습실.
  구조·명령은 `README.md`, `image/aisec/aisec`(aisec 명령), `windows/install.ps1` 참고.
- 같은 방식의 선행 사례: `C:\Projects\network-security\netsec-lab`(NetSec Lab). 그쪽 `docs/img/g01~g17`이 이번 캡처의 본보기다
  (창 단위로 잘린 PNG, 사용자 계정 이름 가림).
- 이미 끝난 것: 리눅스에서 실행형 Week 7개가 교수자용 expected와 일치, GitHub Actions rc1·rc2 빌드 성공
  (`build-report.txt`: doctor 문제 0, selftest 모두 정상, 설치 파일 246MB).
- 이번에 할 일: **이 PC에서 rc2를 실제로 설치·사용·제거해 보며(3단계 시험) 안내서용 화면을 캡처**한다.

## 1. 지켜야 할 것

- 이 PC에는 NetSec Lab(`netsec-lab` 배포판)과 Docker Desktop 등이 있을 수 있다. **시작 전과 끝에 `wsl -l -v`를 기록**해 다른 배포판이 바뀌지 않았는지 확인한다.
- 교수자용 패키지(모범 답안·expected)를 학생 실습 폴더에 남기지 않는다(selftest 비교 후 지움).
- 캡처에 사용자 계정 이름(`homyu`)이나 개인 파일·알림이 보이면 가린다(검은 상자 또는 흐림). NetSec 커밋 57880df와 같은 방식.
- 설치 파일은 코드 서명이 없다. SmartScreen 화면은 캡처만 하고, ‘추가 정보 → 실행’은 교수님이 직접 누르게 하거나 교수님 허락을 받고 진행한다.

## 2. 준비

```powershell
# 캡처 스크립트: 앞에 있는 창(또는 -Full 전체 화면)을 docs\shots\<이름>.png 로 저장
# tools\cap.ps1 은 저장소에 들어 있다(UTF-8 BOM)
# 사용: powershell -ExecutionPolicy Bypass -File tools\cap.ps1 g04-welcome [-Full] [-Delay 1.5]
wsl -l -v > docs\shots\wsl-before.txt
```

설치 파일: `https://github.com/homyungkim/aisec-lab/releases/tag/v2027.1-rc2`
SHA-256은 같은 페이지의 `AISecLab-Setup-2027.1.exe.sha256`과 비교한다. 브라우저로 받아야 SmartScreen이 뜬다
(curl로 받으면 인터넷 영역 표시(Zone.Identifier)가 없어 경고가 안 나온다. 그때는 그 화면을 건너뛰고 기록만 남긴다).

## 3. 캡처 목록 (파일명 고정, `docs\shots\`)

| 파일 | 화면 | 어떻게 |
|---|---|---|
| g01-releases | GitHub Release 페이지(설치 파일·sha256·build-report 보이게) | 브라우저 창 |
| g02-hash | PowerShell에서 `Get-FileHash ...exe` 결과와 .sha256 내용 | PowerShell 창 |
| g03-smartscreen | SmartScreen 경고(‘추가 정보’ 누른 뒤 ‘실행’ 버튼 보이는 상태) | 창 |
| g04-welcome | 설치 마법사 시작 화면(사양 안내) | 창 |
| g05-license | 실습 수칙 동의 화면 | 창 |
| g06-ready | 설치 준비 화면 | 창 |
| g07-progress | 설치 중 PowerShell 창(5단계 진행 메시지, 끝난 상태) | 창 |
| g08-finish | 설치 완료 화면 | 창 |
| g09-startmenu | 시작 메뉴의 AISec Lab 폴더(바로가기 4개) | 시작 메뉴 영역 |
| g10-terminal | ‘AISec Lab 터미널’ 첫 화면(환영 문구) | 터미널 창 |
| g11-doctor | `aisec doctor` | 터미널 |
| g12-week03 | `aisec week 03` → `python student_lab.py` 결과 | 터미널 |
| g13-submission | 탐색기: `%USERPROFILE%\AISecLab\Week03_FGSM\submission`(PNG·CSV) | 탐색기 |
| g14-week07 | `aisec week 07` → `python policy_check.py` | 터미널 |
| g15-excel | Excel로 연 `Week01_Asset_Trust_Boundary\report\asset_register_template.csv`(한글 정상) | Excel |
| g16-submit | `aisec submit 03`(PASS와 제출용 zip 경로) | 터미널 |
| g17-zip | 탐색기: `%USERPROFILE%\AISecLab\제출물` | 탐색기 |
| g18-llm | (선택) `aisec llm setup` 끝난 화면 | 터미널 |
| g19-uninstall | 시작 메뉴 ‘AISec Lab 제거’ 실행 창 | 창 |

터미널 화면은 명령을 직접 치거나, 새 창에 명령을 넣어 띄운다. 예:

```powershell
wt.exe -w new wsl.exe -d aisec-lab --cd ~ -- bash -lic "echo '$ aisec doctor'; aisec doctor; exec bash"
Start-Sleep 6; powershell -ExecutionPolicy Bypass -File tools\cap.ps1 g11-doctor
```

창 크기는 가능하면 NetSec 캡처와 비슷하게(터미널 약 1900×1200, 마법사는 기본 크기) 맞춘다.
설치 마법사는 일반 실행(무인 설치 아님)으로 띄워야 g04~g08이 나온다.

## 4. 3단계 시험 (캡처와 함께 확인·기록)

`docs\verify-2027.1-rc2.md`에 표로 남긴다(항목 · 결과 · 걸린 시간 · 비고).

1. 설치 시간(마법사 시작~완료), 설치 기록 파일 `%TEMP%\aisec-lab-install-*.log`의 마지막 20줄
2. `aisec doctor` 결과(문제 0인지), `aisec check`
3. 교수자용 비교: `C:\AI 보안의 이해와 실제\작업본\r17_출판사전달\실습\AI_Security_Lab_Instructor.zip`을 임시 폴더에 풀고
   터미널에서 `aisec selftest /mnt/c/.../AI_Security_Lab_Instructor_Package` → 7개 Week 모두 ‘정상 expected CSV n개 일치’인지.
   **Week03이 교재 값(0.76·0.28)과 같은지** 꼭 기록. 끝나면 풀어 둔 교수자용 폴더를 지운다.
4. Week03 실행 시간(`/mnt/c` 실습 폴더 속도 확인. 리눅스 기준 약 7~10초)
5. Excel에서 CSV 한글이 깨지지 않는지(g15)
6. `aisec open`이 탐색기를 여는지
7. 제거 → `%USERPROFILE%\AISecLab`이 남는지, `wsl -l -v`에서 aisec-lab만 사라졌는지, 시작 메뉴·설치된 앱 목록에서 빠졌는지
8. **다시 설치** → 기존 실습 폴더를 그대로 쓰는지(‘실습 폴더가 이미 있습니다’), Week03 submission 결과가 남아 있는지
9. 끝에 `wsl -l -v > docs\shots\wsl-after.txt`, 시작 전과 비교
10. (선택) `aisec llm setup` 시간·메모리, `python llm_track.py --model qwen2.5:1.5b --repeat 1` 결과

문제가 나오면 고치지 말고 먼저 기록한다(화면도 캡처, 파일명 `fail-*.png`). 명백한 스크립트 오류는 고쳐도 되지만
`image/`·`windows/` 변경은 커밋 메시지에 이유를 쓰고 새 태그(`v2027.1-rc3`)로 다시 빌드한다.

## 5. 마치면

- `docs\shots\`(PNG, 가린 것 표시), `docs\verify-2027.1-rc2.md`를 커밋하고 push한다(교수님 확인 후).
- 클라우드 대화에 돌려줄 한 줄 요약: 캡처 몇 장, 시험 통과/실패 항목, rc3 필요 여부.
