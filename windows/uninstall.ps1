# aisec-lab 제거: 배포판(디스크 포함)과 바로가기만 지운다.
# 실습 폴더(%USERPROFILE%\AISecLab, 학생 작업물)와 WSL 기능, 다른 배포판은 그대로 둔다.
param([string]$Distro = "aisec-lab", [string]$InstallDir = "$env:LOCALAPPDATA\AISecLab", [switch]$Yes)
$ErrorActionPreference = 'Continue'
if (-not $Yes) {
  # 기본값은 '아니오'다. Enter만 누르면 제거하지 않는다(rc2 시험에서 실수로 제거된 일이 있었다).
  $a = Read-Host "AISec Lab을 제거합니다. 실습 폴더($env:USERPROFILE\AISecLab)는 남습니다. 계속할까요? (y/N)"
  if ("$a".Trim() -notmatch '^(y|yes|예)$') { Write-Host "제거하지 않았습니다."; Start-Sleep -Seconds 3; exit 0 }
}
$exists = (wsl.exe -l -q) -replace "`0", '' | Where-Object { $_.Trim() -eq $Distro }
if ($exists) {
  wsl.exe --terminate $Distro *> $null
  wsl.exe --unregister $Distro
}
Remove-Item -Recurse -Force (Join-Path ([Environment]::GetFolderPath('Programs')) 'AISec Lab') -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force $InstallDir -ErrorAction SilentlyContinue
# 이 스크립트가 설치 폴더 안에서 실행 중이면 폴더가 남는다. 끝난 뒤 지우도록 예약한다.
if (Test-Path $InstallDir) { Start-Process cmd.exe -ArgumentList "/c timeout /t 3 /nobreak >nul & rmdir /s /q `"$InstallDir`"" -WindowStyle Hidden }
# 시작 메뉴로 제거해도 Windows "설치된 앱" 목록에 남지 않게 Inno Setup 제거 항목을 지운다.
Remove-Item -Force 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\{0E05DFFD-1C6C-4D82-BC1B-43E35C617776}_is1' -ErrorAction SilentlyContinue
Write-Host "aisec-lab을 제거했습니다. 실습 폴더($env:USERPROFILE\AISecLab)와 WSL 기능은 그대로 두었습니다."
