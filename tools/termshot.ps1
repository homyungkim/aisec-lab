# Open a new terminal window on aisec-lab, run commands through tools/shot.sh, wait, capture it (1900x1200).
#   powershell -ExecutionPolicy Bypass -File tools\termshot.ps1 g11-doctor 15 "aisec doctor"
param([Parameter(Mandatory=$true)][string]$Name, [int]$Wait = 10, [int]$W = 1900, [int]$H = 1200,
      [Parameter(ValueFromRemainingArguments=$true)][string[]]$Cmds)
$title = "AISec-$($Name.Split('-')[0])"
$wtArgs = @('-w','new','--title',$title,'--suppressApplicationTitle','wsl.exe','-d','aisec-lab','--cd','~','--','bash','-li','/mnt/c/Projects/aisec-lab/tools/shot.sh')
# wt treats ';' as its own separator, so escape it; quote each command for wt's command line
$wtArgs += $Cmds | ForEach-Object { '"' + ($_ -replace ';','\;' -replace '"','\"') + '"' }
Start-Process wt.exe -ArgumentList $wtArgs
Start-Sleep $Wait
& powershell -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'capw.ps1') $Name -Title "^$title`$" -W $W -H $H -Delay 1

