# Capture a window chosen by title (regex) or process name: bring it to front, optionally resize, save PNG.
#   powershell -ExecutionPolicy Bypass -File tools\capw.ps1 <Name> -Title <regex> [-Proc <name>] [-W 1900 -H 1200] [-Delay 1.2] [-NoActivate]
param([Parameter(Mandatory=$true)][string]$Name, [string]$Title = '.', [string]$Proc = '',
      [int]$W = 0, [int]$H = 0, [double]$Delay = 1.2, [string]$Keys = '', [switch]$Print, [switch]$NoActivate, [switch]$List,
      [string]$OutDir = "C:\Projects\aisec-lab\docs\shots")
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public class CW {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EP cb, IntPtr l);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsZoomed(IntPtr h);
  [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);
  [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h, int x, int y, int w, int hh, bool r);
  [StructLayout(LayoutKind.Sequential)] public struct R { public int L, T, Rr, B; }
  [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr h, int a, out R r, int s);
  public static List<IntPtr> All() { var l = new List<IntPtr>(); EnumWindows((h, p) => { if (IsWindowVisible(h)) l.Add(h); return true; }, IntPtr.Zero); return l; }
  public static string T(IntPtr h) { var s = new StringBuilder(512); GetWindowText(h, s, 512); return s.ToString(); }
}
"@
[CW]::SetProcessDPIAware() | Out-Null
$cands = foreach ($wh in [CW]::All()) {
  $t = [CW]::T($wh); if (-not $t) { continue }
  $procId = 0; [CW]::GetWindowThreadProcessId($wh, [ref]$procId) | Out-Null
  $pn = (Get-Process -Id $procId -ErrorAction SilentlyContinue).ProcessName
  if ($t -match $Title -and ($Proc -eq '' -or $pn -eq $Proc)) { [pscustomobject]@{H=$wh; Title=$t; Proc=$pn} }
}
if ($List) { $cands | Format-Table -AutoSize | Out-String -Width 250; return }
if (-not $cands) { Write-Error "no window matches '$Title' / '$Proc'"; exit 1 }
$hw = @($cands)[0].H
if ($W -gt 0 -and $H -gt 0 -and [CW]::IsZoomed($hw)) { [CW]::ShowWindow($hw, 9) | Out-Null; Start-Sleep -Milliseconds 400 }
if (-not $NoActivate) {
  if ([CW]::IsIconic($hw)) { [CW]::ShowWindow($hw, 9) | Out-Null }

  for ($try = 0; $try -lt 3 -and [CW]::GetForegroundWindow() -ne $hw; $try++) {
    [CW]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero); [CW]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero)  # ALT tap unlocks SetForegroundWindow
    [CW]::SetForegroundWindow($hw) | Out-Null
    Start-Sleep -Milliseconds 400
  }
}
Start-Sleep -Milliseconds 300
$front = ([CW]::GetForegroundWindow() -eq $hw) -and -not $Print   # -Print: always render the window itself (safe when other windows cover it)
if (-not $front -and $Keys) { Write-Error 'target window is not in front; no keys sent, nothing captured'; exit 2 }
if ($W -gt 0 -and $H -gt 0) { [CW]::MoveWindow($hw, 40, 20, $W, $H, $true) | Out-Null; Start-Sleep -Milliseconds 500 }
if ($Keys) { Add-Type -AssemblyName System.Windows.Forms; Start-Sleep -Milliseconds 400; [System.Windows.Forms.SendKeys]::SendWait($Keys) }
Start-Sleep -Milliseconds ([int]($Delay * 1000))
$r = New-Object CW+R; [CW]::DwmGetWindowAttribute($hw, 9, [ref]$r, 16) | Out-Null
$x=$r.L; $y=$r.T; $w=$r.Rr-$r.L; $h=$r.B-$r.T
New-Item -ItemType Directory -Force $OutDir | Out-Null
if ($front) {
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($x, $y, 0, 0, $bmp.Size)
} else {
  # not in front: render the window itself (PW_RENDERFULLCONTENT) and crop the invisible resize border
  $wr = New-Object CW+R; [CW]::GetWindowRect($hw, [ref]$wr) | Out-Null
  $full = New-Object System.Drawing.Bitmap ($wr.Rr-$wr.L), ($wr.B-$wr.T)
  $fg = [System.Drawing.Graphics]::FromImage($full); $dc = $fg.GetHdc(); [CW]::PrintWindow($hw, $dc, 2) | Out-Null; $fg.ReleaseHdc($dc); $fg.Dispose()
  $bmp = $full.Clone((New-Object System.Drawing.Rectangle ($x-$wr.L), ($y-$wr.T), $w, $h), $full.PixelFormat); $full.Dispose()
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  Write-Host "(PrintWindow: window was not in front)"
}
$out = Join-Path $OutDir "$Name.png"; $bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
"$out  ${w}x${h}  [$(@($cands)[0].Title)]"







