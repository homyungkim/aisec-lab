# /etc/profile.d/aisec.sh: 로그인 셸 공통 설정
export PATH=/opt/aisec/venv/bin:$PATH
export MPLBACKEND=Agg

# Week05 LLM 트랙: 받은 모델이 있는데 Ollama가 응답하지 않으면 백그라운드로 시작한다.
# (WSL은 마지막 터미널을 닫으면 배포판과 함께 Ollama도 끈다. 새 터미널을 열면 여기서 다시 켠다.)
# 대화형 셸에서만 한다(설치 스크립트의 'bash -lc' 등에서는 켜지 않음). 로그: ~/.ollama/serve.log
# 받은 모델 확인: Ollama 0.40은 목록을 models/manifests-v2/에 blobs를 가리키는 심볼릭 링크로,
# 예전 판은 models/manifests/에 파일로 둔다. 둘 다 보도록 '폴더가 아닌 항목'을 찾는다.
if [ -n "${PS1:-}" ] && command -v ollama >/dev/null 2>&1 \
   && [ -n "$(find "$HOME/.ollama/models" -path '*/manifests*' ! -type d -print -quit 2>/dev/null)" ] \
   && ! curl -fs --max-time 1 "${OLLAMA_HOST:-http://127.0.0.1:11434}/api/tags" >/dev/null 2>&1; then
  mkdir -p "$HOME/.ollama" && (setsid nohup ollama serve >"$HOME/.ollama/serve.log" 2>&1 </dev/null &)
fi
