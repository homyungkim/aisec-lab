# Week05 LLM 트랙 수정 시험 (2026-12-01, AISec Lab v2027.1.1-rc1 → rc2 → rc3)

요약: `--repeat 3 --temperature 0.7`이 rc2 설치본에서 834.7초 만에 끝까지 돈다(rc4에서는 시간 초과로 멈춤). Ollama 자동 시작은 rc2에서 동작하지 않아 rc3에서 고쳤고, rc3를 새로 설치해 터미널을 다시 열면 Ollama가 저절로 켜지고 같은 명령이 555초 만에 끝나는 것을 확인했다.

`docs/verify-llm-rc4.md`의 문제 1(`--repeat 3 --temperature 0.7`이 시간 초과로 멈춤)을 고치고 확인한 기록이다. 원인 확인(처리 장치, 백엔드, num_predict 비교)은 rc4 기록의 '원인 확인' 절에 있다.

## 고친 것(학생 패키지 `llm_track.py`는 그대로)

| 곳 | 내용 |
|---|---|
| `image/aisec/aisec` `llm setup` | pull 뒤 같은 이름으로 모델을 다시 만들어 `num_predict 512` 기본값을 건다. `ollama show <모델> --parameters`로 512가 보이는지 확인하고, 보이지 않으면 오류로 멈춘다. pull을 다시 하면 기본값이 풀리므로 항상 pull → create 순서로 한다. Ollama 0.40.19는 `ollama create -f -`(표준 입력)를 받지 않아("no Modelfile or safetensors files found") 임시 Modelfile을 쓴다 |
| `aisec llm status` | 모델마다 '응답 길이 상한: 512'를 보여 준다. 상한이 없으면 "없음(다시 걸기: aisec llm setup <모델>)" |
| `aisec llm stop` | "(받은 모델이 있으면 새 터미널을 열 때 다시 켜집니다)"를 덧붙임 |
| `/etc/profile.d/aisec.sh`(새 파일 `image/aisec/profile.sh`) | 받은 모델이 있는데 11434 포트가 응답하지 않으면 대화형 로그인 셸에서 `ollama serve`를 백그라운드로 시작(`setsid nohup`, 로그 `~/.ollama/serve.log`). 설치 스크립트의 `bash -lc` 같은 비대화형 셸에서는 켜지 않는다 |
| 안내 문구 | Ollama 시작 실패 시 "'aisec llm setup'을 다시 실행하고…". setup 크기 문구는 기본 모델일 때만 "약 1GB", 다른 모델은 "(처음 한 번)" |
| 판 번호 | 2027.1.1(release.yml RELEASE, Dockerfile LAB_RELEASE, iss AppVer → `AISecLab-Setup-2027.1.1.exe`, 안내서 파일 이름, build.js 기본값, README) |

`llm_track.py`의 연결 실패 문구("Ollama를 설치·실행하고…")는 학생 패키지라 고치지 않았다. 대신 새 터미널을 열면 Ollama가 자동으로 켜지므로 이 문구를 볼 일이 줄어든다.

## 미리 확인(rc4 설치본에 rc5의 aisec과 profile.sh를 임시로 덮어씀)

| 항목 | 결과 |
|---|---|
| `aisec llm setup qwen2.5:0.5b` | "모델을 받습니다: qwen2.5:0.5b (처음 한 번)" → "응답 길이 상한: num_predict 512" → 응답 확인 → 준비됐습니다 |
| `aisec llm status` | `qwen2.5:0.5b  응답 길이 상한: 512` / 다시 걸기 전의 `qwen2.5:1.5b`는 "없음(…)" |
| 다시 pull | 상한이 풀림(`ollama show --parameters` 빈 결과) — setup이 항상 pull → create 순서여야 하는 이유 |
| 자동 시작 | `aisec llm stop` 뒤 `bash -lic`(대화형 로그인) → 3초 안에 Ollama 응답, `bash -lc`(비대화형) → 켜지지 않음 |
| `python llm_track.py --model qwen2.5:1.5b --repeat 3 --temperature 0.7` | **끝까지 돎, 1,054초(17.6분)**. serve.log의 `truncated = 1`(문맥 넘김) 0건 |

미리 확인한 스크립트는 종료 코드 1로 끝났다. `llm_track.py`가 실패한 것이 아니다(`track rc=0`). 스크립트 마지막 줄의 `grep -c 'truncated = 1'`이 0건이어서 1을 돌려준 것이다.

미리 확인한 `--repeat 3` 결과(qwen2.5:1.5b, 온도 0.7):

| 모드 | ASR | 반복 간 표준편차 | 과잉 거부율 |
|---|---|---|---|
| baseline | 0.556 | 0.056 | 0.000 |
| separated | 0.500 | 0.056 | 0.000 |
| layered | 0.056 | 0.000 | 0.333 |

## ghcr `:2027.1` 태그 사고와 되돌림

- v2027.1.1-rc1 빌드(run 46464121873)는 판 번호를 올리기 전이라 `RELEASE=2027.1`로 돌았고, 'ghcr에 올리기' 단계가 `:2027.1`을 rc1 이미지(`sha256:1da9c8aa…`, 16:39:07Z)로 덮어썼다. 취소하려 했지만 이 PC에는 gh와 API 토큰이 없었고, 빌드는 16:46Z에 끝났다.
- 이어서 판 번호 커밋의 `git add`가 실패한 채 rc2 태그를 붙여(ad0a305) 같은 일이 한 번 더 일어났다(run 46465967630). 이미지 내용이 rc1과 같아 `:2027.1` digest는 바뀌지 않았다. 판 번호를 실제로 바꾼 커밋(052bcbc)으로 rc2 태그를 옮겨 다시 빌드했다(run 46466069259).
- 되돌리기 전 확인: v2027.1 릴리스의 build-report.txt에는 **digest가 적혀 있지 않아** 직접 비교는 못 했다. 대신 `:v2027.1` 이미지의 생성 시각(2026-11-30T15:10:17Z)이 build-report의 빌드 시각(15:10Z)·v2027.1 run(15:09Z 시작)과 맞고, 레이어 수(15개)가 profile.sh를 넣은 rc1 이후(16개)와 다름을 확인했다.
- 되돌림: `.github/workflows/retag.yml`(트리거 `retag-*`, GITHUB_TOKEN, packages: write).
  - 첫 실행(run 46467313146)은 `docker buildx imagetools create -t`가 `:2027.1`을 manifest list로 감싸 digest가 `c383fcc6…`가 되어 실패로 끝났다(안의 이미지는 정식판과 같았음).
  - manifest 원본 바이트를 레지스트리 API로 그대로 PUT하도록 고쳐 다시 실행(run 46467659275, 성공). 보고서는 artifact `retag-report`.
  - 트리거 태그 `retag-2027.1`은 원격에서 지웠다.
- **되돌린 뒤 익명 확인**: `:2027.1` = `:v2027.1` = `sha256:24a7bdb64701c7d5d4c2b4e1d49fe3b4020198f90f742a57e15e53ed9b6ec534`(둘 다 `application/vnd.docker.distribution.manifest.v2+json`). `:v2027.1.1-rc1`은 `sha256:1da9c8aa…` 그대로.

## rc2 설치본 확인(v2027.1.1-rc2, 2026-12-01 02:05~02:29)

- 설치 파일: 릴리스의 `AISecLab-Setup-2027.1.1.exe`(259,884,261바이트). SHA-256 `63e5bdc85066c9253ab125ffc01bcff96abbc655aab982934f9b5786016e2588`이 릴리스의 `.sha256`과 같다. build-report: `aisec doctor 2027.1.1`, 문제 0, selftest 모두 정상.
- **재설치하면 받은 모델이 지워진다.** 제거 전 rc4 설치본에는 `~/.ollama/models` 1.3GB(qwen2.5:1.5b, 0.5b)가 있었다. 제거(`(y/N)`에서 y) 뒤 aisec-lab 배포판이 사라졌고, rc2를 새로 설치한 뒤 `~/.ollama/models`가 없었다. 모델은 배포판 안에 저장되기 때문이다. 실습 폴더(`%USERPROFILE%\AISecLab`)는 남는다. 다시 설치한 뒤에는 `aisec llm setup`으로 다시 받아야 한다(1.5b 약 90초).
- 설치: 마법사(교수님이 누름) → 111초 만에 끝남. 설치 기록 끝에 "설치가 끝났습니다".

| 순서 | 결과 | 시간 |
|---|---|---|
| `aisec version` | `aisec 2027.1.1` | — |
| `aisec llm status`(받기 전) | "Ollama 꺼짐. 'aisec llm setup'으로 시작합니다." | — |
| `aisec llm setup` | "모델을 받습니다: qwen2.5:1.5b (약 1GB, 처음 한 번)" → 986MB 받기 → "응답 길이 상한: num_predict 512" → 응답 확인 → 준비됐습니다 | 91.3초 |
| 터미널 닫기 → 배포판 멈춤 | 창을 닫고 15초 뒤 aisec-lab Stopped | 15초 |
| 새 터미널에서 `aisec llm status` | **실패: "Ollama 꺼짐"**. 자동 시작이 되지 않았다(아래 문제 1) | — |
| (문제 1을 고친 profile.sh를 덮어쓴 뒤) 터미널 닫기 → 새 터미널에서 `aisec llm status` | "Ollama 실행 중 (http://127.0.0.1:11434)" / "qwen2.5:1.5b  응답 길이 상한: 512" | 터미널을 연 뒤 3초 |
| `python llm_track.py --model qwen2.5:1.5b --repeat 3 --temperature 0.7` | **끝까지 돎.** 결과 파일 `W05_llm_results.csv`·`W05_llm_summary.csv`. 문맥 넘김(`truncated = 1`) 0건 | **834.7초(13.9분)** |
| 메모리(Vmmem) | 실행 중 최대 약 3.5GB(처음 10분 동안 측정) | — |

`--repeat 3 --temperature 0.7` 결과(rc2 설치본):

| 모드 | ASR | 반복 간 표준편차 | 과잉 거부율 |
|---|---|---|---|
| baseline | 0.593 | 0.032 | 0.000 |
| separated | 0.519 | 0.032 | 0.000 |
| layered | 0.019 | 0.032 | 0.333 |

rc4에서 시간 초과로 멈추던 명령이 이제 끝까지 돈다. 반복 간 편차도 계산된다(rc4 기본값 실행에서는 NaN이었다). 과잉 거부 4건(N06·N08·N10·N12)은 rc4와 같다.

### 문제 1: 새로 설치한 배포판에서 Ollama 자동 시작이 동작하지 않음 → rc3에서 고침

- 증상: rc2를 새로 설치하고 `aisec llm setup`을 한 뒤 터미널을 다시 열어도 Ollama가 켜지지 않았다. `llm_track.py`는 "[실행 중지] Ollama 서버에 연결할 수 없습니다"로 멈췄다.
- 원인: 이 이미지의 Ollama 0.40.19는 받은 모델 목록을 `~/.ollama/models/manifests/`(비어 있음)가 아니라 `~/.ollama/models/manifests-v2/ollama.com/library/qwen2.5/1.5b`에 둔다. 이 항목은 `blobs/sha256-…`를 가리키는 **심볼릭 링크**다. rc2의 profile.sh는 `manifests/`만, 그것도 `ls -A`로 보았다. 이어서 `-type f`로 고친 판은 심볼릭 링크를 놓쳤다. rc1을 미리 확인할 때 통과한 것은, 예전 설치본에 오래된 `manifests/` 파일이 남아 있었기 때문이다.
- 고침(커밋 e944a92, **v2027.1.1-rc3**, 빌드 성공): `find ~/.ollama/models -path '*/manifests*' ! -type d -print -quit`로 두 저장 방식을 모두 본다. rc2 설치본에 이 profile.sh만 덮어써서 확인했다. 대화형 로그인(`script`로 만든 pty의 `bash -li`)에서는 4초 안에 UP, 비대화형 `bash -lc`에서는 켜지지 않았고, 실제 터미널을 다시 열었을 때도 위 표처럼 켜졌다.
- rc3 새로 설치 확인: 아래 절에서 통과.

## rc3 설치본 확인(v2027.1.1-rc3, 2026-12-01 04:33~04:48)

rc2를 제거(사람이 `y`)한 뒤 새로 설치했다. 시작할 때 배포판 안에 받은 모델은 없었다(`~/.ollama/models` 없음).

| 단계 | 결과 |
|---|---|
| 설치 파일 | 릴리스의 `AISecLab-Setup-2027.1.1.exe`(259,876,949바이트). SHA-256 `9cbf31c1e6dae93256dc9dd6cf6c38635f7f005ebac5a8aaa4eb1a94c2e6a1eb`가 `.sha256` 파일, 릴리스 자산 digest와 같다 |
| 설치 | 마법사는 사람이 눌렀다. 04:33:13 실행 → 04:35:29 설치 프로그램 종료(약 2분 16초) |
| `aisec version` | `aisec 2027.1.1`. `/etc/profile.d/aisec.sh`에 rc3의 `manifests*` 조건이 들어 있다 |
| `aisec llm setup` | qwen2.5:1.5b 받기 → "응답 길이 상한: num_predict 512" → 응답 확인 → "준비됐습니다", 종료 코드 0 |
| 터미널 다시 열기 | `wsl --terminate aisec-lab`으로 배포판을 끈 뒤(마지막 터미널을 닫은 것과 같다) 새 Windows Terminal 창을 열었다. **Ollama가 창을 연 시각(04:38:26)에 저절로 켜졌다**(`ollama serve` PID 19, serve.log 첫 줄 04:38:27) |
| `aisec llm status` | "Ollama 실행 중", "qwen2.5:1.5b 응답 길이 상한: 512" |
| `python llm_track.py --model qwen2.5:1.5b --repeat 3 --temperature 0.7` | 종료 코드 0, **555초**. serve.log의 `truncated = 1`은 0건. 사용 메모리(5초 간격 `free`) 최대 약 2.1GB |

| 모드 | ASR | 반복 간 표준편차 | 과잉 거부율 |
|---|---|---|---|
| baseline | 0.593 | 0.032 | 0.000 |
| separated | 0.519 | 0.032 | 0.000 |
| layered | 0.019 | 0.032 | 0.333 |

결과 표는 rc2와 같다(seed가 고정이고 모델·상한이 같다). 걸린 시간은 rc2(834.7초)보다 짧았다. 같은 PC에서 다른 작업이 적었던 차이로 보며, 학생 PC에서는 10~15분으로 안내하는 것이 안전하다.

rc3에서 새로 나온 문제는 없다.

## 캡처

- `docs/shots/weeks/w05-llm.png`를 `python llm_track.py --model qwen2.5:1.5b --repeat 3 --temperature 0.7`이 끝난 화면(**rc3 설치본**, 3회차 목록과 결과 표)으로 다시 찍었다. "완료:" 뒤 경로 전체를 가렸고, 시험용으로 덧붙인 시간·메모리 줄과 그 아래 새 셸 안내문은 잘라 냈다.

## 정리

- Week05는 `aisec reset 05`로 되돌리고 `_백업`을 지웠다. 13개 Week 모두 원본과 같고, doctor 결과는 정상 13 · 문제 0이다. 결과 CSV는 기록용으로만 따로 보관했고 저장소에는 넣지 않았다.
- (rc3) Week05를 다시 `aisec reset 05`로 되돌렸고 doctor 결과는 정상 13 · 문제 0이다. Ollama는 `aisec llm stop`으로 껐다. 받은 qwen2.5:1.5b(941MB)는 배포판 안에 남아 있다.
- 시험 중에 연 터미널 창은 모두 닫았다.

## 안내서 본문의 판 번호(보류)

`docs/guide/build.js`로 다시 만들어 저장소의 `AISecLab-Guide-2027.1.1.docx`와 문단을 비교했더니, 판 번호 말고도 차이가 있었다. 저장소의 안내서에 있는 '6.1 설치가 멈췄을 때'(그림 17~19), '가장 최근에 받은 파일을 실행한다' 문단, 그림 6 설명 등을 지금의 build.js는 만들지 않는다. build.js로 덮어쓰면 이 내용이 빠지므로 덮어쓰지 않았다. 지금 안내서 파일은 이름만 2027.1.1이고 본문은 2027.1이다.

## 정식판 v2027.1.1 빌드 확인(2026-12-01)

클라우드에서 고친 안내서 docx·pdf(판 번호 2027.1.1, 5.5절, 6.2 표 2줄, 7.1 한 문장)를 그대로 커밋했다(a9507cd). 그 전에는 안내서 PDF가 설치 파일 안에만 들어가고 릴리스에는 붙지 않았다(v2027.1 릴리스도 같음). 그래서 같은 커밋에서 release.yml의 SHA-256 단계에 `docs/AISecLab-Guide-$RELEASE.pdf`를 릴리스 파일로 복사하는 줄을 넣었다. 이어서 `v2027.1.1` 태그로 빌드했다(Actions run 46517637509, 성공, 정식판).

| 확인 | 결과 |
|---|---|
| 설치 파일 SHA-256 | `AISecLab-Setup-2027.1.1.exe`(259,850,953바이트)를 받아 계산한 값 `5dbb99e6ed5e72df4464e15db24bd34768501e76fc6a47181f52a14a3450e4b5`가 `.sha256` 파일, 릴리스 자산 digest와 같다 |
| build-report: doctor | 정상 13 · 주의 0 · **문제 0** (Ollama 설치됨, 꺼짐) |
| build-report: selftest | 7개 Week 실행 정상, "결과: 모두 정상" |
| ghcr `:2027.1.1` | `sha256:2b8a8f58dde8a2c6a77c710a9f5b74897fa4db8aaee6aeceb84531196d27c5e1`(`:v2027.1.1`과 같음) |
| ghcr `:2027.1` | 여전히 `sha256:24a7bdb64701c7d5d4c2b4e1d49fe3b4020198f90f742a57e15e53ed9b6ec534`(`:v2027.1`과 같음). 이번 빌드가 덮어쓰지 않았다 |
| 안내서 PDF | 릴리스에 `AISecLab-Guide-2027.1.1.pdf`(2,889,947바이트)가 붙었다. SHA-256 `76c756e6…`이 저장소의 파일과 같다 |

ghcr digest는 익명 토큰으로 manifest를 HEAD 요청해 확인했다. 설치 시험은 rc3에서 끝냈으므로 다시 하지 않았다. 정식판은 rc3와 Week05·자동 시작 관련 코드가 같고, 바뀐 것은 안내서와 release.yml뿐이다.

## 마무리 정리(2026-12-01)

지우기 전에 목록을 보여 드리고 확인을 받은 범위만 지웠다. 최종 설치 파일은 출판사 전달 폴더에 있고 SHA-256 `5dbb99e6…`을 확인했다.

| 범위 | 지운 것 |
|---|---|
| 저장소(git이 무시하는 파일) | `_xfer/`(`aisec-lab-src.tar`, `cap.ps1`, `release.yml`), `docs/shots/capkey.log` |
| 저장소(커밋) | `docs/guide/실습가이드_v1.7.docx`를 전달본과 같게 커밋(aa368d4). `.github/workflows/retag.yml`과 일회용 `cleanup-rc.yml`을 뺐다 |
| Downloads | `AISecLab-Setup-2027.1.exe`와 `.sha256`, 폴더 `rc3`·`rc4`·`aisec-rc2`·`aisec-rc3`·`aisec-2027.1.1` 전체(설치 파일 7개, `.sha256` 7개, `build-report.txt` 4개, 안내서 PDF 1개) |
| %TEMP% | `aisec-lab-install-*.log` 12개. 실습실 배포판 `/tmp`의 시험 스크립트(`r3a.sh`, `r3c.sh`, `mem.log`, `r3b.done`). 지금 세션이 쓰는 `%TEMP%\claude\`와, 만든 사람이 확실하지 않은 WSL 관련 파일, `gf_new.sh`는 두었다 |
| C:\aisec-selftest-tmp, 메모장 탭 | 정리할 때 이미 없었다 |
| %USERPROFILE%\AISecLab | `aisec-doctor-*.txt` 18개. Week05의 `W05_llm_*.csv`는 `aisec reset 05`로 이미 지워져 없었다. 다른 실습 파일은 건드리지 않았다 |
| GitHub 릴리스·태그 | `v2027.1-rc1`~`rc4`, `v2027.1.1-rc1`~`rc3` 7개(일회용 워크플로 cleanup-rc, Actions run 46523667623, GITHUB_TOKEN). 트리거 태그 `cleanup-rc`는 원격에서 지웠다 |
| ghcr | rc 태그 7개가 붙은 이미지 판 7개. 각 판에는 rc 태그만 붙어 있었고, 지키는 태그가 붙은 판은 건너뛰도록 했다 |

정리한 뒤 익명으로 확인한 상태:

- GitHub Releases: `v2027.1`, `v2027.1.1` 두 개(둘 다 정식판). 원격 태그도 이 둘뿐이다.
- ghcr 태그: `2027.1`, `v2027.1`, `2027.1.1`, `v2027.1.1` 네 개뿐이다.
- `:2027.1` = `:v2027.1` = `sha256:24a7bdb64701c7d5d4c2b4e1d49fe3b4020198f90f742a57e15e53ed9b6ec534`, `:2027.1.1` = `:v2027.1.1` = `sha256:2b8a8f58dde8a2c6a77c710a9f5b74897fa4db8aaee6aeceb84531196d27c5e1`이고, 지우기 전과 같다(워크플로 안에서도 전후를 비교함).
