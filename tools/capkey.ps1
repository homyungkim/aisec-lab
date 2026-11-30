# Hotkey capture: each F9 press saves the foreground window as the next name in -Names; F10 skips a name; Esc+F9 quits.
#   powershell -ExecutionPolicy Bypass -File tools\capkey.ps1 -Names g03-smartscreen,g04-welcome,...
param([Parameter(Mandatory=$true)][string[]]$Names, [string]$OutDir = "C:\Projects\aisec-lab\docs\shots",
      [string]$Log = "C:\Projects\aisec-lab\docs\shots\capkey.log")
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class CK {
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern short GetAsyncKeyState(int k);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [StructLayout(LayoutKind.Sequential)] public struct R { public int L, T, Rr, B; }
  [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr h, int a, out R r, int s);
  public static string T(IntPtr h) { var s = new StringBuilder(512); GetWindowText(h, s, 512); return s.ToString(); }
}
"@
$Names = @($Names | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
[CK]::SetProcessDPIAware() | Out-Null
New-Item -ItemType Directory -Force $OutDir | Out-Null
$i = 0
"$(Get-Date -f 'HH:mm:ss') start: $($Names -join ', ')" | Add-Content $Log -Encoding UTF8
while ($i -lt $Names.Count) {
  Start-Sleep -Milliseconds 60
  $f9 = [CK]::GetAsyncKeyState(0x78) -band 0x8000; $f10 = [CK]::GetAsyncKeyState(0x79) -band 0x8000
  $esc = [CK]::GetAsyncKeyState(0x1B) -band 0x8000
  if ($f9 -and $esc) { "$(Get-Date -f 'HH:mm:ss') quit" | Add-Content $Log -Encoding UTF8; break }
  if ($f10) { "$(Get-Date -f 'HH:mm:ss') skip $($Names[$i])" | Add-Content $Log -Encoding UTF8; $i++; [console]::Beep(500,120); while ([CK]::GetAsyncKeyState(0x79) -band 0x8000) { Start-Sleep -Milliseconds 50 }; continue }
  if (-not $f9) { continue }
  while ([CK]::GetAsyncKeyState(0x78) -band 0x8000) { Start-Sleep -Milliseconds 50 }
  Start-Sleep -Milliseconds 250
  $hw = [CK]::GetForegroundWindow()
  $r = New-Object CK+R; [CK]::DwmGetWindowAttribute($hw, 9, [ref]$r, 16) | Out-Null
  $w = $r.Rr - $r.L; $h = $r.B - $r.T
  if ($w -le 0 -or $h -le 0) { continue }
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
  $out = Join-Path $OutDir "$($Names[$i]).png"; $bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()
  "$(Get-Date -f 'HH:mm:ss') $($Names[$i]) ${w}x${h} [$([CK]::T($hw))]" | Add-Content $Log -Encoding UTF8
  [console]::Beep(1200,120); $i++
}
"$(Get-Date -f 'HH:mm:ss') done" | Add-Content $Log -Encoding UTF8

