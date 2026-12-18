# PeteLift job runner v2. Start it once in PowerShell from the animation-engine folder:
#   powershell -ExecutionPolicy Bypass -File petelift-runner.ps1
# It watches .\jobs for *.job files that Claude drops in and runs ONLY:
#   - engine commands:  render | still | sheet | check | doctor   (animation engine, .venv python)
#   - blender <script.py> [args]   where the script lives in Documents\petelift-engine\blender\
# Logs go to .\jobs\done. Close the window (or Ctrl+C) to stop it.

$ErrorActionPreference = 'Continue'
$root = $PSScriptRoot
Set-Location $root
$py = Join-Path $root '.venv\Scripts\python.exe'
$jobs = Join-Path $root 'jobs'
$done = Join-Path $jobs 'done'
$pl = Join-Path (Split-Path $root -Parent) 'petelift-engine'
$scripts = Join-Path $pl 'blender'
New-Item -ItemType Directory -Force $jobs, $done | Out-Null

$blender = $null
foreach ($c in @(Get-ChildItem 'C:\Program Files\Blender Foundation\*\blender.exe' -ErrorAction SilentlyContinue | Sort-Object FullName -Descending)) {
    $blender = $c.FullName; break
}
if (-not $blender) { $cmd = Get-Command blender -ErrorAction SilentlyContinue; if ($cmd) { $blender = $cmd.Source } }

$engineCmds = @('render', 'still', 'sheet', 'check', 'doctor')
$safeArg = '^[A-Za-z0-9_\-\.\\/:=,]+$'

Write-Host "PeteLift runner v2 watching $jobs"
Write-Host ("Blender: " + ($(if ($blender) { $blender } else { 'NOT FOUND (install it, then restart this runner)' })))
while ($true) {
    foreach ($f in Get-ChildItem $jobs -Filter *.job -File | Sort-Object LastWriteTime) {
        $name = $f.BaseName
        $log = Join-Path $done "$name.log"
        $words = (Get-Content $f.FullName -Raw).Trim() -split '\s+'
        Move-Item $f.FullName (Join-Path $done "$name.job") -Force
        $cmd, $rest = $words
        $bad = $rest | Where-Object { $_ -notmatch $safeArg -or $_ -match '\.\.' }
        if ($bad) { "REFUSED: unsafe argument in: $words" | Out-File $log -Encoding utf8; continue }
        "START $(Get-Date -Format o)  $words" | Out-File $log -Encoding utf8
        Write-Host "$(Get-Date -Format HH:mm:ss)  running $name : $words"
        if ($engineCmds -contains $cmd) {
            & $py -m engine $cmd @rest 2>&1 | Out-File $log -Append -Encoding utf8
        } elseif ($cmd -eq 'blender') {
            $script, $args2 = $rest
            $full = Join-Path $scripts $script
            if (-not $blender) { "REFUSED: Blender not found" | Out-File $log -Append -Encoding utf8; continue }
            if ($script -notmatch '^[A-Za-z0-9_\-]+\.py$' -or -not (Test-Path $full)) {
                "REFUSED: script must be a .py file in $scripts" | Out-File $log -Append -Encoding utf8; continue
            }
            & $blender -b --factory-startup -P $full -- @args2 2>&1 | Out-File $log -Append -Encoding utf8
        } else {
            "REFUSED: allowed: $($engineCmds -join ', '), blender" | Out-File $log -Append -Encoding utf8; continue
        }
        "EXIT $LASTEXITCODE  $(Get-Date -Format o)" | Out-File $log -Append -Encoding utf8
        Write-Host "$(Get-Date -Format HH:mm:ss)  finished $name (exit $LASTEXITCODE)"
    }
    Start-Sleep -Seconds 3
}
