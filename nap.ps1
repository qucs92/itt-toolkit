Set-Location $PSScriptRoot
$code = Get-Clipboard -Raw
if (-not $code -or -not $code.StartsWith("# PATCH")) { Write-Host "Clipboard khong phai ban va. Bam Copy o khoi code roi chay lai."; exit 1 }
Set-Content .\patch.py $code -Encoding UTF8
[Console]::OutputEncoding = [Text.Encoding]::UTF8; $env:PYTHONUTF8 = "1"
py -3.13 .\patch.py
