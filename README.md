# AISec Lab · AI 보안 교재 실습실

『AI 보안의 이해와 실제 — 생성형 AI·에이전트·자율시스템의 위협과 대응』(도서출판 홍릉) 13개 장 공식 실습(Week01~Week13)을
학생 PC에서 바로 실행하는 환경이다. 실습 환경 전체를 컨테이너 이미지 하나로 만들고,
Windows에서는 그 이미지를 실습 전용 WSL 배포판(`aisec-lab`)으로 가져온다.
PC에 설치된 Python, 다른 WSL 배포판, Docker Desktop은 바뀌지 않는다.

> 현재 상태: 2027.1.3 정식판(2026-12-06). 2027.1.2에서 바뀐 것은 교재 r18의 용어 통일(KISA 「인공지능(AI) 보안 안내서」 기준: 중독→오염, 자격증명→인증정보, 다층 방어→심층 방어, 위험 처리 수용·감소·전가·회피, 자산 등록부→자산 목록 등)을 실습 패키지 README·보고서 양식·Week06 출력 문구와 실습 안내서·실습 수칙에 반영한 것뿐이며, 실습 코드의 동작·데이터·Python 패키지는 그대로다. 실습 안내서: docs/AISecLab-Guide-2027.1.3.pdf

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

1. `AISecLab-Setup-2027.1.exe`를 실행한다.
2. 시작 메뉴 > AISec Lab > **AISec Lab 터미널**을 연다.
3. `aisec check` → `aisec week 05` → `python student_lab.py` → `aisec submit 05`

실습 폴더는 `%USERPROFILE%\AISecLab`(예: `C:\Users\student\AISecLab`)이다. Excel과 탐색기로 바로 열 수 있고,
실습실을 제거해도 남는다.

## 사용 (macOS·Linux, Docker)

```bash
mkdir -p ~/AISecLab
docker run -it --rm -v ~/AISecLab:/home/student/aisec-lab ghcr.io/homyungkim/aisec-lab:2027.1.3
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
