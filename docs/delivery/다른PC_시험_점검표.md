# AISec Lab 다른 PC 시험 점검표

시험 판: AISecLab-Setup-2027.1.exe (v2027.1-rc4 이후 최신) · 걸리는 시간: 30~60분 · 시험하는 사람: 조교·학생 누구나

이 점검표는 개발 PC(Windows 11, 메모리 32GB, WSL 설치됨)와 **조건이 다른 PC**에서 학생이 실제로 혼자 설치하고 실습할 수 있는지 확인하기 위한 것이다. 설명서는 『AISec Lab 실습 안내서』만 보고, 막힌 곳은 고치지 말고 그대로 적는다.

## 1. 시험할 PC (가능한 만큼, 최소 1대)

| 구분 | 조건 | 왜 |
|---|---|---|
| A | **WSL이 한 번도 설치되지 않은** Windows 11 PC | 관리자 권한 요청과 재부팅 경로를 아직 시험하지 않았다 |
| B | Windows 10 22H2, 메모리 8GB 노트북 | 학생이 가장 많이 쓰는 사양 |
| C | 학과 실습실(관리 PC) | 관리자 권한·WSL이 막혀 있는지 확인 |

## 2. 시작 전에 적을 것

- PC 구분(A/B/C), Windows 판(설정 > 시스템 > 정보), 메모리, 빈 디스크, CPU
- WSL이 있는지: PowerShell에서 `wsl --version` 결과(없으면 ‘없음’)

## 3. 순서와 기록

| # | 할 일 | 기대 결과 | 결과(통과/실패/메모) | 걸린 시간 |
|---|---|---|---|---|
| 1 | 자료실(또는 Releases)에서 설치 파일 받기 | Edge 경고가 나와도 안내서 3.1대로 받을 수 있다 | | |
| 2 | `Get-FileHash`로 SHA-256 확인 | .sha256과 같다 | | |
| 3 | 설치 파일 실행 | SmartScreen이 나오면 [추가 정보] → [실행] | | |
| 4 | (A만) WSL 설치 요청 | 관리자 권한 요청 → 재부팅 안내 → 재부팅 후 설치 파일 다시 실행 | | |
| 5 | 설치 마법사 진행 | PowerShell 창이 5단계를 마치고 ‘10초 뒤 이 창을 닫습니다’ | | |
| 6 | 시작 메뉴 > AISec Lab > AISec Lab 터미널 | 환영 문구가 보인다 | | |
| 7 | `aisec doctor` | ‘문제 0’ (메모리 8GB면 ‘주의’가 있을 수 있음) | | |
| 8 | `aisec week 03` → `python student_lab.py` | 표가 나오고 오류가 없다 | | |
| 9 | `aisec week 05` → `python student_lab.py` | ASR 표가 나온다 | | |
| 10 | `aisec open 01` → report의 CSV를 Excel로 열기 | 한글이 깨지지 않는다 | | |
| 11 | `aisec submit 03` | PASS와 제출용 zip 경로 | | |
| 12 | 시작 메뉴 > AISec Lab 제거 → Enter만 | ‘제거하지 않았습니다’ | | |
| 13 | 다시 제거 → `y` | aisec-lab만 지워지고 `%USERPROFILE%\AISecLab`은 남는다 | | |

## 4. 돌려줄 것

- 이 표(채운 것)
- 실패한 곳의 화면 캡처(Win+Shift+S). 계정 이름이 보이면 가린다.
- 설치 기록: `%TEMP%\aisec-lab-install-날짜.log`
- 진단 보고서: `%USERPROFILE%\AISecLab\aisec-doctor-날짜.txt`
- 안내서를 읽고 헷갈렸던 문장(쪽 번호와 함께)

## 5. 지켜야 할 것

- 실습은 교육용 모의 데이터로만 한다. 시험 PC의 다른 WSL 배포판·Docker Desktop은 건드리지 않는다.
- 학과 실습실 PC는 관리자에게 미리 알리고 시험한다. 시험이 끝나면 13번으로 제거한다.
