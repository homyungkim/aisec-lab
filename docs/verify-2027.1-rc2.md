# 3단계 시험 기록: AISec Lab v2027.1-rc2

- 날짜: 2026-11-30 (21:00~22:20)
- PC: Windows 11 Home 10.0.26300, 메모리 31.5GB(WSL 할당 15GB), 8코어, WSL 2.6.3.0, 화면 2880×1800(200%)
- 설치 파일: `AISecLab-Setup-2027.1.exe` 257,566,652바이트, Edge로 받음
- SHA-256 `CA0D0173900C0D3B672A46D2FBBFBAEBA1BCA2DE93F1EBA86D768891220DBD6D`: Release의 `.sha256`와 **일치**
- 시작 전과 끝의 `wsl -l -v`: `docs/shots/wsl-before.txt`, `wsl-after.txt`. **두 파일이 같다**(Ubuntu, Ubuntu-24.04, docker-desktop은 그대로, aisec-lab은 시험 끝에 제거된 상태). 이 PC에는 netsec-lab 배포판이 없었다.

## 결과 요약

| # | 항목 | 결과 | 걸린 시간 | 비고 |
|---|---|---|---|---|
| 1 | 설치(마법사 시작~완료) | 통과 | 마법사 약 1분 13초(21:25:56~21:27:09, 클릭 시간 포함), install.ps1 21초(21:26:42~21:27:03) | 기록 파일 마지막 20줄은 아래에 있다. 다시 설치할 때도 21초(22:11:03~22:11:24) |
| 2 | `aisec doctor` / `aisec check` | 통과 | doctor 7~9초 | doctor: 정상 13, 주의 0, 문제 0. check: 모든 필수 항목 PASS |
| 3 | 교수자용 selftest | 통과(아래 참고) | 17초 | 결과 "모두 정상". 6개 Week는 expected CSV 일치. **Week07은 expected 비교 없이 "실행 정상"만 나온다.** 교수자용 폴더는 지웠다 |
| 3a | Week03과 교재 값(0.76·0.28) | **다름, 허용 범위 안** | | 이 PC 값은 adv_trained_accuracy가 ε=0.10에서 0.7733, ε=0.20에서 0.2689(→0.77·0.27). 실습 폴더, /tmp 복사본, 교수자용 복사본, PYTHONHASHSEED=0 어느 쪽에서 돌려도 같다. selftest 허용 오차 0.02 안이라 near로 판정한다. Week03 README_FIRST가 이미 "교재 0.76·0.28, Windows 실행 0.78·0.29"처럼 소수 둘째 자리 차이를 안내한다 |
| 4 | Week03 실행 시간(`/mnt/c` 실습 폴더) | 통과 | 8.4초 | 리눅스 기준 7~10초 안. selftest(/tmp)에서는 7.6초 |
| 5 | Excel에서 CSV 한글 | 통과 | | UTF-8 BOM. `asset_register_template.csv`는 머리글이 영문뿐이라 한글을 확인할 수 없어서, 같은 Week01의 `data/component_cards.csv`로 캡처했다(g15) |
| 6 | `aisec open` | 통과 | | 탐색기에서 `%USERPROFILE%\AISecLab`이 열린다 |
| 7 | 제거 | 통과 | | 실습 폴더(파일 112개, 제출 zip 포함)는 남는다. `wsl -l`에서는 aisec-lab만 사라진다. 시작 메뉴 폴더, 설치 폴더, 설치된 앱 항목(HKCU Uninstall 키)이 모두 지워진다 |
| 8 | 다시 설치 | 통과 | 21초 | 기록에 "실습 폴더가 이미 있습니다"가 남는다. Week03 submission(21:39 결과)과 제출 zip이 그대로 남아 있다 |
| 9 | 끝의 `wsl -l -v` | 통과 | | 시작 전과 같다 |
| 8b | 사고 뒤 다시 설치(22:20) | 통과 | 20초(22:20:36~22:20:56) | "실습 폴더가 이미 있습니다". doctor 문제 0. Week03 결과(21:39)와 제출 zip이 남아 있고 시작 메뉴도 다시 생겼다. 시험을 마친 지금은 aisec-lab이 설치된 상태다(wsl-after.txt는 제거 직후 기록) |
| 10 | (선택) `aisec llm setup` | 하지 않음 | | 모델 내려받기가 커서 이번에는 건너뛰었다 |

## 발견한 점(고치지 않고 기록만 함)

1. **설치 스크립트가 실패해도 마법사는 "완료"를 띄운다(rc3 후보).** `AISecLab.iss`의 `[Run]`이 install.ps1의 종료 코드를 보지 않는다. 21:49에 제거하지 않고 다시 설치했을 때 install.ps1은 "[오류] 이미 'aisec-lab' 배포판이 있습니다…"로 멈췄다(`%TEMP%\aisec-lab-install-20261130-2149.log`). 그런데 PowerShell 창이 바로 닫혀서 학생은 이 문구를 볼 수 없다. 고칠 방향은 두 가지다. install.ps1이 실패하면 창을 멈춰 두거나(Read-Host), [Code]에서 종료 코드를 확인해 마법사에 오류를 띄운다.
2. **설치 PowerShell 창은 끝나자마자 닫힌다.** 그래서 5단계가 끝난 화면(g07)을 찍을 수 없었다. g07은 [3/5] 진행 중 화면이다. 마지막 결과는 기록 파일에만 남는다. 1번과 함께 "끝나면 Enter로 닫기"를 넣으면 안내서 캡처와 학생 확인이 모두 쉬워진다.
3. **제거 확인 질문의 기본값이 '예'다.** `uninstall.ps1`은 `(Y/n)`이라서 Enter만 눌러도 제거된다. 이번 시험에서 캡처하려고 제거 창을 띄워 두었다가 의도하지 않게 제거가 진행됐다(22:17경, 실습 폴더는 남았다. 22:20에 다시 설치했다). 학생 실수를 줄이려면 `(y/N)`처럼 기본값을 '아니오'로 바꾸는 편이 좋다.
4. **SmartScreen 경고가 뜨지 않았다.** Edge는 받을 때 '확인되지 않음'으로 보류했고, 교수님이 '유지'를 눌러 받았다. 받은 파일에는 Zone.Identifier가 없었다. 다시 설치하기 전에 ZoneId=3을 붙였는데도 SmartScreen 창은 나오지 않았다(이 PC의 SmartScreen 설정 때문일 수 있다). g03은 찍지 못했다. 안내서에는 Edge 다운로드 보류 화면(…→유지→그래도 유지)을 따로 넣는 편이 맞아 보인다.
5. 시작 메뉴 바로가기는 3개(제거, 터미널, 실습 폴더)다. '실습 안내서'는 `AISecLab-Guide-*.pdf`가 있어야 만들어지므로 rc2에서는 3개가 맞다.
6. 설치 기록 파일의 doctor 부분은 한글 글자 사이가 벌어져 있다(예: "정 상  실 습  폴 더"). wsl.exe 출력을 PowerShell 기록이 받을 때 생기는 인코딩 흔적이다. 화면 표시에는 문제가 없다.
7. selftest에서 Week07은 expected CSV 비교가 없다(교수자용 패키지에 Week07 expected가 없거나 비교 대상이 아님). 인계 문서에는 "7개 Week 모두 '정상 expected CSV n개 일치'"로 적혀 있으니 확인이 필요하다.

## 설치 기록 파일 마지막 20줄 (`aisec-lab-install-20261130-2126.log`, 사용자 이름은 가림)

```
  실습 폴더: C:\Users\<사용자>\AISecLab
정상  pandas                 2.3.3
정상  matplotlib             3.11.2
정상  sklearn                1.9.1
정상  torch                  2.15.0+cpu
정상  torch 연산            CPU 계산 정상
정상  실습 폴더           Week 13개 · C:\Users\<사용자>\AISecLab
정상  쓰기 권한           가능
정상  메모리               15GB
정상  빈 디스크           655GB
정상  Ollama                 설치됨(꺼짐, 선택 과제 때 'aisec llm setup')

정상 13 · 주의 0 · 문제 0   보고서: C:\Users\<사용자>\AISecLab\aisec-doctor-20261130-2126.txt

[5/5] 바로가기
  시작 메뉴 > AISec Lab
**********************
Windows PowerShell 기록 끝
종료 시간: 20261130212703
**********************
```

(원문은 6번처럼 한글 사이가 벌어져 있다. 읽기 쉽게 붙여 적었다.)

## 캡처 (`docs/shots/`)

| 파일 | 상태 | 가린 것 |
|---|---|---|
| g01-releases | 있음 | 없음 |
| g02-hash | 있음 | 없음(프롬프트를 `PS Downloads>`로 줄여 경로를 숨김) |
| g03-smartscreen | **없음** | SmartScreen이 뜨지 않음(발견 4) |
| g04-welcome | 있음 | 없음 |
| g05-license | 있음 | 없음 |
| g06-ready | 있음 | 없음 |
| g07-progress | 있음(rc4 설치가 끝난 화면으로 바꿈) | 경로의 사용자 이름 5곳. rc2 창은 바로 닫혀 찍지 못했다(발견 2) |
| g08-finish | 있음 | 없음 |
| g09-startmenu | 있음 | 전체 화면 캡처를 시작 메뉴만 남게 자름. 아래쪽 계정 이름을 가림 |
| g10-terminal | 있음 | 없음 |
| g11-doctor | 있음 | 경로의 사용자 이름 2곳 |
| g12-week03 | 있음 | 경로의 사용자 이름 |
| g13-submission | 있음 | 주소 표시줄의 사용자 이름, 탐색 창의 개인 폴더 |
| g14-week07 | 있음 | 경로의 사용자 이름 |
| g15-excel | 있음 | 오른쪽 위 계정 머리글자 |
| g16-submit | 있음 | 경로의 사용자 이름 |
| g17-zip | 있음 | 주소 표시줄의 사용자 이름, 탐색 창의 개인 폴더 |
| g18-llm | 없음 | 선택 항목이라 하지 않음 |
| g19-uninstall | 있음 | 프롬프트의 사용자 이름. 실수로 제거되지 않도록 `uninstall.ps1`에서 확인 질문까지만 남긴 복사본(창 제목 "AISec Lab 제거")을 띄워 찍었다. 문구와 창 모양은 실제와 같다 |

캡처 도구: `tools/capw.ps1`(창 제목으로 골라 찍기, 크기 맞추기), `tools/capkey.ps1`(F9를 누를 때 앞 창 찍기), `tools/termshot.ps1`와 `tools/shot.sh`(새 터미널 창에서 명령 실행 후 찍기), `tools/mask.ps1`(검은 상자로 가리기, 자르기).

## rc3·rc4: 발견 1~3, 6 수정 확인 (2026-11-30 22:30~23:30, 같은 PC)

수정 커밋은 929f062(rc3)와 516ece2(rc4)다. 두 빌드 모두 GitHub Actions 성공, SHA-256 일치, build-report "doctor 문제 0, selftest 모두 정상"이다.

| 항목 | rc3 | rc4 | 근거 |
|---|---|---|---|
| 실패(배포판이 이미 있음, 코드 5): 설치 창이 Enter를 누를 때까지 남는가 | 통과 | 통과 | `shots/rc3-fail-ps.png` |
| 실패: 마법사가 종료 코드를 받아 오류 창을 띄우는가 | 통과 | 통과 | Inno 기록 "install.ps1 exit code: 5", `shots/rc3-fail-msgbox.png` |
| 실패: 마침 화면이 "설치를 마치지 못했습니다"와 기록 경로를 보여 주는가 | 일부(경로가 잘리고 마지막 줄이 안 보임) | 통과(`%TEMP%\파일 이름`) | `shots/rc3-fail-finish.png`, `shots/rc4-fail-finish.png` |
| 정상 설치: 종료 코드 0, 10초 뒤 창 닫힘 | 통과 | 통과 | Inno 기록 "exit code: 0", 안내 문구 뒤 10초 |
| 설치 기록의 doctor 한글 | 통과 | 통과 | 글자 사이가 벌어지지 않음 |
| 설치 창 화면의 doctor 줄 | **실패**(줄이 계단처럼 밀림) | 통과 | wsl.exe가 도는 동안 찍던 것을 다 받은 뒤 찍게 바꿈. `shots/g07-progress.png` |
| 설치 기록의 import 완료 문구 | 실패("작작업업을을") | 통과 | import 출력도 받아서 찍음 |
| 제거 확인 `(y/N)`: Enter만 누르면 제거하지 않는가 | 통과 | (rc3과 같은 파일) | "제거하지 않았습니다", aisec-lab 남음. `shots/rc3-uninstall-enter.png` |
| 제거 확인: `y`를 입력하면 제거되는가 | 통과 | 통과 | `wsl -l`에서 aisec-lab만 사라지고 실습 폴더는 남음 |
| 다시 설치하면 실습 폴더를 그대로 쓰는가 | 통과 | 통과 | "실습 폴더가 이미 있습니다" |

남은 점:
- 다시 설치할 때 `Downloads`에 같은 이름의 rc2 설치 파일이 있어 rc2를 실행한 일이 한 번 있었다. 학생에게는 "가장 최근에 받은 파일을 실행하세요"라고 안내한다.
- 실패해도 Inno의 제거 항목과 `%LOCALAPPDATA%\AISecLab` 파일은 남는다. 'AISec Lab 제거'로 정리되므로 그대로 둔다.
- SmartScreen 화면(g03)은 여전히 찍지 못했다.
- 시험을 마친 지금은 rc4가 설치된 상태다(`shots/wsl-after-rc4.txt`). 다른 배포판은 시작 전과 같다.
