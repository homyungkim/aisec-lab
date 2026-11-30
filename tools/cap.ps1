# 실습 안내서용 화면 캡처: 지금 앞에 있는 창(또는 -Full 이면 전체 화면)을 PNG로 저장한다.
#   powershell -w hidden -ExecutionPolicy Bypass -File cap.ps1 <이름> [-Full] [-Delay 초]
param([Parameter(Mandatory=$true)][string]$Name, [switch]$Full, [double]$Delay = 1.2,
      [string]$OutDir = "C:\Projects\aisec-lab\docs\shots")
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W {
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [StructLayout(LayoutKind.Sequential)] public struct R { public int L, T, Rr, B; }
  [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr h, int a, out R r, int s);
}
"@
[W]::SetProcessDPIAware() | Out-Null
Start-Sleep -Milliseconds ([int]($Delay * 1000))
New-Item -ItemType Directory -Force $OutDir | Out-Null
if ($Full) { $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; $x=$b.X; $y=$b.Y; $w=$b.Width; $h=$b.Height }
else {
  $r = New-Object W+R; [W]::DwmGetWindowAttribute([W]::GetForegroundWindow(), 9, [ref]$r, 16) | Out-Null
  $x=$r.L; $y=$r.T; $w=$r.Rr-$r.L; $h=$r.B-$r.T
}
$bmp = New-Object System.Drawing.Bitmap $w, $h
$g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($x, $y, 0, 0, $bmp.Size)
$bmp.Save((Join-Path $OutDir "$Name.png"), [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
