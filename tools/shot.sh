#!/bin/bash
# Terminal screenshot helper: for each argument print a prompt line + the command, run it and time it,
# then leave an interactive shell. An argument starting with '@' runs silently (setup such as cd).
# ' </dev/null' is hidden from the shown command line (used to let 'aisec week NN' return).
#   wt.exe -w new --title AISec-g12 --suppressApplicationTitle wsl.exe -d aisec-lab --cd ~ -- \
#     bash -li /mnt/c/Projects/aisec-lab/tools/shot.sh "aisec week 03 </dev/null" "@cd ~/aisec-lab/Week03_FGSM" "python student_lab.py"
export AISEC_QUIET=1
cd "$HOME/aisec-lab" 2>/dev/null
clear
for c in "$@"; do
  if [[ $c == @* ]]; then eval "${c#@}"; continue; fi
  p="${PWD/#$HOME/\~}"
  printf '\033[1;32mstudent@aisec-lab\033[0m:\033[1;34m%s\033[0m$ %s\n' "$p" "${c% </dev/null}"
  start=$(date +%s.%N)
  eval "$c"
  end=$(date +%s.%N)
  python3 -c "import sys; print(f'{$end-$start:.1f}s', sys.argv[1])" "$c" >> /tmp/shot-times.txt
done
# final prompt in the current folder (a new bash would cd back to ~/aisec-lab via .bashrc)
printf '\033[1;32mstudent@aisec-lab\033[0m:\033[1;34m%s\033[0m$ ' "${PWD/#$HOME/\~}"
exec sleep infinity
