# 인계 3: Week05 실제 LLM 트랙 시험

작성 2026-11-30 · 이어받는 곳: 이 PC의 Claude Code 세션(`C:\Projects\aisec-lab`) · Week별 캡처(HANDOFF-weeks) 다음에 한다.

## 목적

Week05 선택 과제(`llm_track.py`, Ollama)는 아직 한 번도 실제로 돌려 보지 않았다. AISec Lab rc4 설치 상태에서 처음부터 끝까지 확인하고 안내서용 화면 2장을 찍는다.

## 순서

1. AISec Lab 터미널에서 `aisec llm status` → ‘Ollama 꺼짐’ 확인
2. `aisec llm setup` (기본 모델 qwen2.5:1.5b, 약 1GB) → 받는 시간, 응답 확인 문장 기록
   - 캡처: `docs/shots/g18-llm.png` (setup이 끝나고 ‘준비됐습니다’가 보이는 화면)
3. `aisec week 05` → `python llm_track.py --model qwen2.5:1.5b --repeat 3 --temperature 0.7`
   - 걸린 시간, 출력 파일(submission 안), ASR·과잉 거부 수치 기록
   - 캡처: `docs/shots/weeks/w05-llm.png`
4. `aisec llm stop` → `aisec llm status`로 꺼졌는지 확인
5. 메모리 사용: 실행 중 작업 관리자의 Vmmem/VmmemWSL 메모리 기록
6. (가능하면) `aisec llm setup qwen2.5:0.5b`로 작은 모델도 한 번

## 기록

`docs/verify-llm-rc4.md`에 위 항목과 문제점을 적는다. 오류가 나면 고치지 말고 먼저 기록한다.
명백한 aisec 명령 오류는 고쳐도 되지만, 고치면 커밋 메시지에 이유를 쓰고 rc5로 빌드한다.
캡처의 계정 이름은 한 글자도 보이지 않게 경로 전체를 가린다.

## 마치면

커밋·push(교수님 확인 후)하고, 클라우드 대화에 한 줄 요약(받는 시간, 실행 시간, 메모리, 문제 수)을 돌려준다.
