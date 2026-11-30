# Open a CSV in Excel through COM, auto-fit columns (capped), capture the window with capw -Print, close without saving.
#   powershell -ExecutionPolicy Bypass -File tools\xlshot.ps1 <Name> <csv path> [-W 2600 -H 1600] [-MaxCol 40] [-OutDir dir]
param([Parameter(Mandatory=$true)][string]$Name, [Parameter(Mandatory=$true)][string]$Csv,
      [int]$W = 2600, [int]$H = 1600, [double]$MaxCol = 40, [string]$OutDir = "C:\Projects\aisec-lab\docs\shots")
$xl = New-Object -ComObject Excel.Application
try {
  $xl.Visible = $true; $xl.DisplayAlerts = $false
  $wb = $xl.Workbooks.Open($Csv)
  $ws = $wb.Worksheets.Item(1)
  [void]$ws.UsedRange.Columns.AutoFit()
  foreach ($col in $ws.UsedRange.Columns) { if ($col.ColumnWidth -gt $MaxCol) { $col.ColumnWidth = $MaxCol } }
  [void]$ws.Range("A1").Select()
  $xl.WindowState = -4143   # xlNormal
  Start-Sleep -Seconds 2
  $title = [IO.Path]::GetFileNameWithoutExtension($Csv)
  & powershell -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'capw.ps1') $Name -Title ("^" + [regex]::Escape($title) + " - Excel") -Proc EXCEL -W $W -H $H -Delay 2 -Print -OutDir $OutDir
} finally {
  if ($wb) { $wb.Close($false) }
  $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
}
