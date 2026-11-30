; Inno Setup 6 스크립트: AISecLab-Setup-<판>.exe
; 컴파일: ISCC.exe AISecLab.iss  (같은 폴더에 aisec-lab-rootfs.tar, install.ps1, uninstall.ps1, 실습수칙.txt, [AISecLab-Guide-<판>.pdf])
; 보통은 GitHub Actions release 워크플로의 installer 작업이 만든다. 이 파일은 UTF-8(BOM)으로 저장한다(Inno Setup이 한글을 바르게 읽게).
; 실습 이미지가 작아(Docker·이미지 묶음 없음) 설치 파일 하나로 끝난다. 인터넷이 없는 실습실에서도 설치된다.
; 2027.1은 코드 서명을 하지 않는다(NetSec Lab과 같은 결정). SHA-256 값을 자료실에 함께 싣는다.
#define AppVer "2027.1"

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

[Run]
Filename: "powershell.exe"; \
  Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\setup\install.ps1"" -Rootfs ""{app}\setup\aisec-lab-rootfs.tar"" -InstallDir ""{app}"""; \
  StatusMsg: "실습실을 설치하는 중입니다(2~5분)..."; Flags: waituntilterminated

[UninstallRun]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\uninstall.ps1"" -Yes"; Flags: waituntilterminated; RunOnceId: "aiseclab-unreg"

[Messages]
korean.WelcomeLabel2=AI 보안 교재 실습실을 설치합니다.%n%n- 실습 전용 WSL 배포판(aisec-lab)을 따로 만들고 그 안의 Python 3.11에서 실습합니다.%n- PC에 설치된 Python, 다른 WSL 배포판, Docker Desktop은 바꾸지 않습니다.%n- 실습 폴더는 사용자 폴더 아래 AISecLab 에 만들고, 제거해도 남깁니다.%n- WSL이 없는 PC는 관리자 권한과 재부팅이 한 번 필요합니다.%n- 빈 디스크 5GB, 메모리 4GB 이상(LLM 선택 과제는 8GB)이 필요합니다.
