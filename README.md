# AISec Lab · AI 보안 교재 실습실

『AI 보안의 이해와 실제 — 생성형 AI·에이전트·자율시스템의 위협과 대응』(도서출판 홍릉) 13개 장 공식 실습(Week01~Week13)을
학생 PC에서 바로 실행하는 환경이다. 실습 환경 전체를 컨테이너 이미지 하나로 만들고,
Windows에서는 그 이미지를 실습 전용 WSL 배포판(`aisec-lab`)으로 가져온다.
PC에 설치된 Python, 다른 WSL 배포판, Docker Desktop은 바뀌지 않는다.

> 현재 상태: 2027.1.5 정식판(2026-12-13). 교재 r18 최종본(출판사 전달본, 2026-12-13)과 같은 내용이다.
> 2027.1.4에서 바뀐 것: Week13 안내(README_FIRST.txt, report/default_topic_brief.txt)의 교재 표·그림 번호를 최종본에 맞춤(표 13-16, 그림 13-4).
> 실습 코드·데이터·Python 패키지와 실행 결과는 2027.1.4와 같다.

## 교재와 맞는 판

| 교재 | 저장소 태그 | 설치 파일·이미지 |
|---|---|---|
| r18(초판, 2027) | `book-r18` (= `v2027.1.5`) | `AISecLab-Setup-2027.1.5.exe`, `ghcr.io/homyungkim/aisec-lab:2027.1.5` |

교재 부록 D에는 장과 실습의 연결(표 D-1)만 싣고, **주차별 진행 방법은 이 저장소에서 최신으로 유지한다.**
책과 똑같은 실습 자료가 필요하면 `book-r18` 태그를, 그 뒤에 고친 판은 아래 변경 이력과 Releases를 본다.

## 주차별 실습 안내

- 실습가이드(Week01~Week13 목표·준비 자료·단계별 진행·정상 완료 기준·제출 전 점검): [`docs/실습가이드.pdf`](docs/실습가이드.pdf)
- 실습실 설치와 사용: [`docs/AISecLab-Guide-2027.1.5.pdf`](docs/AISecLab-Guide-2027.1.5.pdf)
- 각 Week 폴더의 `README_FIRST.txt`: 실행 명령, 제출 파일, 오류 대응

## 변경 이력

| 판 | 날짜 | 바뀐 것 |
|---|---|---|
| 2027.1.5 | 2026-12-13 | 교재 r18 최종본에 맞춰 Week13 안내의 교재 표·그림 번호 수정(표 13-17→13-16, 그림 13-5→13-4). 실습 코드·데이터 변경 없음 |
| 2027.1.4 | 2026-12-09 | 교재 r18 최종본 반영: Week09·10 확장 과제 추가, Week11 기본점수(L×I) 표기, 교재 참조(부록 D·소절 번호) 갱신, 실습가이드 PDF 추가(교재 부록 D.3 대신 이 저장소에서 주차별 안내 제공) |
| 2027.1.3 | 2026-12-06 | 교재 r18 용어 통일(중독→오염, 자격증명→인증정보, 심층 방어, 위험 처리 수용·감소·전가·회피 등) |
| 2027.1.2 | 2026-11 | Week README에 실습 이유 추가 |

## 폴더

| 경로 | 내용 |
|---|---|
| `lab/AI_Security_Lab_Student_Package/` | 학생용 실습 패키지(r18 최종본 zip을 푼 것, 수정하지 않음) |
| `image/` | 실습 이미지 Dockerfile, `aisec` 명령, selftest, WSL 설정 |
| `windows/` | Windows 설치·제거 스크립트와 Inno Setup 스크립트 |
| `tools/` | rootfs 빌드, 학생용 패키지 교체 |
| `.github/workflows/release.yml` | 이미지 빌드와 ghcr.io 업로드, rootfs, 설치 파일, Release 게시 |

교수자용 패키지(모범 답안·expected)는 이 저장소에 넣지 않는다.

## 사용 (학생, Windows)

1. `AISecLab-Setup-2027.1.5.exe`를 실행한다.
2. 시작 메뉴 > AISec Lab > **AISec Lab 터미널**을 연다.
3. `aisec check` → `aisec week 05` → `python student_lab.py` → `aisec submit 05`

실습 폴더는 `%USERPROFILE%\AISecLab`(예: `C:\Users\student\AISecLab`)이다. Excel과 탐색기로 바로 열 수 있고,
실습실을 제거해도 남는다.

## 사용 (macOS·Linux, Docker)

```bash
mkdir -p ~/AISecLab
docker run -it --rm -v ~/AISecLab:/home/student/aisec-lab ghcr.io/homyungkim/aisec-lab:2027.1.5
```

처음 실행하면 비어 있는 `~/AISecLab`에 학생용 패키지를 복사한다. 이후는 Windows와 같다.

## 요구 사양

Windows 10 22H2 이상 또는 Windows 11(x64), CPU 가상화 켜짐, 메모리 4GB 이상(Week05 Ollama 트랙은 8GB), 빈 디스크 5GB.

## 구성

- Python 3.11(공식 `python:3.11-slim` 이미지), numpy·pandas·matplotlib·scikit-learn·torch(CPU 전용) 버전 고정(`image/requirements.lock`)
- Ollama 실행 파일(CPU용)만 포함. 모델은 `aisec llm setup`으로 필요할 때 받는다(Week05 선택 과제).
- 리눅스 Python 3.11에서 실행형 Week 7개(03·05·06·07·08·09·10)의 결과가 교수자용 expected CSV와 같음을 `aisec selftest`로 확인한다.

## 안전 수칙

모든 실습은 교육용 모의 데이터만 쓴다. 실제 서비스·학교 운영 시스템·타인의 계정·실제 차량·로봇·설비에는
공격성 입력이나 코드를 쓰지 않는다.
