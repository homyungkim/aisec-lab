# Black-box (or crop) regions of a capture in place. Rects are x1,y1,x2,y2 in image pixels.
#   powershell -ExecutionPolicy Bypass -File tools\mask.ps1 docs\shots\g11-doctor.png -Rects "868,470,973,502" "868,692,973,724"
#   powershell -ExecutionPolicy Bypass -File tools\mask.ps1 docs\shots\g09-startmenu.png -Crop "576,230,1858,1678"
param([Parameter(Mandatory=$true)][string]$File, [string]$Crop = '', [string[]]$Rects = @())
Add-Type -AssemblyName System.Drawing
$path = (Resolve-Path $File).Path
$src = [System.Drawing.Image]::FromFile($path)
$bmp = New-Object System.Drawing.Bitmap $src; $src.Dispose()
if ($Crop) {
  $c = $Crop.Split(',') | ForEach-Object { [int]$_ }
  $r = New-Object System.Drawing.Rectangle $c[0], $c[1], ($c[2]-$c[0]), ($c[3]-$c[1])
  $n = $bmp.Clone($r, $bmp.PixelFormat); $bmp.Dispose(); $bmp = $n
}
$g = [System.Drawing.Graphics]::FromImage($bmp)
# -File joins array arguments into one string, so read every group of four numbers
$nums = @(($Rects -join ',').Split(',', [StringSplitOptions]::RemoveEmptyEntries) | ForEach-Object { [int]$_ })
$n = 0
for ($i = 0; $i + 3 -lt $nums.Count; $i += 4) {
  $x1 = $nums[$i]; $y1 = $nums[$i+1]; $x2 = $nums[$i+2]; $y2 = $nums[$i+3]
  $g.FillRectangle([System.Drawing.Brushes]::Black, [int]$x1, [int]$y1, [int]($x2-$x1), [int]($y2-$y1)); $n++
}
$g.Dispose(); $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
"masked $File ($n boxes$(if($Crop){', cropped'}))"

