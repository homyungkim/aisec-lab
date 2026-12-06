; Inno Setup 6 스크립트: AISecLab-Setup-<판>.exe
; 컴파일: ISCC.exe AISecLab.iss  (같은 폴더에 aisec-lab-rootfs.tar, install.ps1, uninstall.ps1, 실습수칙.txt, [AISecLab-Guide-<판>.pdf])
; 보통은 GitHub Actions release 워크플로의 installer 작업이 만든다. 이 파일은 UTF-8(BOM)으로 저장한다(Inno Setup이 한글을 바르게 읽게).
; 실습 이미지가 작아(Docker·이미지 묶음 없음) 설치 파일 하나로 끝난다. 인터넷이 없는 실습실에서도 설치된다.
; 2027.1.3은 코드 서명을 하지 않는다(NetSec Lab과 같은 결정). SHA-256 값을 자료실에 함께 싣는다.
#define AppVer "2027.1.3"

[Setup]
AppId={{0E05DFFD-1C6C-4D82-BC1B-43E35C617776}
AppName=AISec Lab (AI 보안 실습실)
AppVersion={#AppVer}
AppPublisher=AI 보안의 이해와 실제
DefaultDirName={localappdata}\AISecLab
DisableDirPage=yes
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.19045
OutputBaseFilename=AISecLab-Setup-{#AppVer}
LicenseFile=실습수칙.txt
Compression=lzma2/normal
SolidCompression=yes
DiskSpanning=no
Uninstallable=yes
UninstallDisplayName=AISec Lab {#AppVer}
WizardStyle=modern
; Inno Setup 6은 시작 페이지를 기본으로 끈다. 사양 안내(WelcomeLabel2)를 보이려고 켠다.
DisableWelcomePage=no

[Languages]
Name: "korean"; MessagesFile: "compiler:Languages\Korean.isl"

[Files]
Source: "install.ps1";   DestDir: "{app}\setup"; Flags: ignoreversion
Source: "uninstall.ps1"; DestDir: "{app}";       Flags: ignoreversion
Source: "AISecLab-Guide-{#AppVer}.pdf"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "aisec-lab-rootfs.tar"; DestDir: "{app}\setup"; Flags: ignoreversion deleteafterinstall

; install.ps1은 [Code]의 CurStepChanged(ssPostInstall)에서 실행한다. [Run]은 종료 코드를 보지 않아서,
; rc2에서는 설치 스크립트가 실패해도 마법사가 '완료'를 띄웠다.


[UninstallRun]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\uninstall.ps1"" -Yes"; Flags: waituntilterminated; RunOnceId: "aiseclab-unreg"

[Messages]
korean.WelcomeLabel2=AI 보안 교재 실습실을 설치합니다.%n%n- 실습 전용 WSL 배포판(aisec-lab)을 따로 만들고 그 안의 Python 3.11에서 실습합니다.%n- PC에 설치된 Python, 다른 WSL 배포판, Docker Desktop은 바꾸지 않습니다.%n- 실습 폴더는 사용자 폴더 아래 AISecLab 에 만들고, 제거해도 남깁니다.%n- WSL이 없는 PC는 관리자 권한과 재부팅이 한 번 필요합니다.%n- 빈 디스크 5GB, 메모리 4GB 이상(LLM 선택 과제는 8GB)이 필요합니다.

[Code]
var
  InstallRan: Boolean;
  InstallRC: Integer;
  InstallLog: String;

// install.ps1 종료 코드별 안내(install.ps1 머리 주석과 맞춘다)
function InstallErrorText(Code: Integer): String;
begin
  case Code of
    3: Result := 'CPU 가상화가 꺼져 있습니다. BIOS/UEFI에서 Intel VT-x 또는 AMD-V(SVM)를 켠 뒤 설치 프로그램을 다시 실행하세요.';
    4: Result := '디스크 빈 공간이 부족합니다. 5GB 이상 비운 뒤 다시 실행하세요.';
    5: Result := '이미 aisec-lab 배포판이 있습니다. 시작 메뉴 > AISec Lab > AISec Lab 제거를 먼저 실행한 뒤 다시 설치하세요(실습 폴더는 지워지지 않습니다).';
    10: Result := 'WSL을 설치했습니다. PC를 재부팅한 뒤 설치 프로그램을 다시 실행하세요.';
    20: Result := '설치는 끝났지만 진단(aisec doctor)에서 문제가 나왔습니다. 설치 기록의 ''문제'' 줄을 확인하세요.';
  else
    Result := '실습실을 설치하지 못했습니다(종료 코드 ' + IntToStr(Code) + ').';
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Params: String;
begin
  if CurStep <> ssPostInstall then Exit;
  InstallLog := ExpandConstant('{%TEMP}') + '\aisec-lab-install-' + GetDateTimeString('yyyymmdd-hhnnss', '-', ':') + '.log';
  Params := '-NoProfile -ExecutionPolicy Bypass -File "' + ExpandConstant('{app}\setup\install.ps1') + '"' +
    ' -Rootfs "' + ExpandConstant('{app}\setup\aisec-lab-rootfs.tar') + '"' +
    ' -InstallDir "' + ExpandConstant('{app}') + '" -LogPath "' + InstallLog + '"';
  if WizardSilent then Params := Params + ' -NoPause';
  WizardForm.StatusLabel.Caption := '실습실을 설치하는 중입니다(2~5분). 열린 PowerShell 창을 닫지 마세요...';
  InstallRan := True;
  if not Exec('powershell.exe', Params, '', SW_SHOW, ewWaitUntilTerminated, InstallRC) then
    InstallRC := -1;
  Log('install.ps1 exit code: ' + IntToStr(InstallRC) + ', log: ' + InstallLog);
  if InstallRC <> 0 then
    SuppressibleMsgBox(InstallErrorText(InstallRC) + #13#10#13#10 + '설치 기록: ' + InstallLog, mbError, MB_OK, IDOK);
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  if (CurPageID = wpFinished) and InstallRan and (InstallRC <> 0) then
  begin
    if InstallRC = 20 then
      WizardForm.FinishedHeadingLabel.Caption := 'AISec Lab 설치: 확인이 필요합니다'
    else
      WizardForm.FinishedHeadingLabel.Caption := 'AISec Lab 설치를 마치지 못했습니다';
    WizardForm.FinishedLabel.Caption := InstallErrorText(InstallRC) + #13#10#13#10 +
      '설치 기록: %TEMP%\' + ExtractFileName(InstallLog) + #13#10#13#10 + '마침을 누르면 설치 프로그램을 닫습니다.';   // 전체 경로는 길어서 잘린다(rc3 시험)
    WizardForm.AdjustLabelHeight(WizardForm.FinishedLabel);
    // rc3에서 마지막 줄이 보이지 않았다. 아래 여백까지 늘려 둔다.
    WizardForm.FinishedLabel.Height := WizardForm.FinishedLabel.Height + ScaleY(60);
  end;
end;