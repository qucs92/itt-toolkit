Set-Location $PSScriptRoot
$code = Get-Clipboard -Raw
if (-not $code -or -not $code.StartsWith("# PATCH")) { Write-Host "Clipboard khong phai ban va. Bam Copy o khoi code roi chay lai."; exit 1 }
Set-Content .\patch.py $code -Encoding UTF8
[Console]::OutputEncoding = [Text.Encoding]::UTF8; $env:PYTHONUTF8 = "1"
py -3.13 .\patch.py
if ($LASTEXITCODE -ne 0) { exit 1 }
Write-Host "Bam sang Studio ngay (8 giay)..."
Start-Sleep 8
py -3.13 .\render31.py test
if ($LASTEXITCODE -eq 0) { Invoke-Item .\preview\tam.jpg }
