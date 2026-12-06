# Builds CN_resume.script: only the runs of CN_study.script whose output file does not exist yet
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$d = 'C:\Program Files (x86)\Scaps3306'
$pf = Join-Path $here 'scaps_path.txt'
if (Test-Path $pf) { $d = (Get-Content $pf | Select-Object -First 1).Trim() }
$done = @{}
Get-ChildItem -Path $d, (Join-Path $env:LOCALAPPDATA 'VirtualStore') -Recurse -Force -Include 'CN_*.iv','CN_*.qe','CN_*.cv','CN_*.eb' -ErrorAction SilentlyContinue | ForEach-Object { $done[$_.Name] = 1 }
$lines = Get-Content (Join-Path $here 'def\CN_study.script')
$out = New-Object System.Collections.Generic.List[string]
$out.Add('// resume of CN_study.script: only runs without an output file')
$out.Add('set errorhandling.overwritefile')
$block = $null; $name = $null; $total = 0; $keep = 0
function Flush { if ($null -ne $block) { $script:total++; if (-not $done.ContainsKey($name)) { $script:keep++; $block | ForEach-Object { $out.Add($_) } } } }
foreach ($l in $lines) {
  if ($l -eq 'clear all') { Flush; $block = New-Object System.Collections.Generic.List[string]; $name = $null }
  if ($null -eq $block -or $l.StartsWith('//')) { continue }
  $block.Add($l)
  if ($l.StartsWith('save results.')) { $name = $l.Split(' ')[-1] }
}
Flush
$dst = Join-Path $d 'script\CN_resume.script'
[System.IO.File]::WriteAllLines($dst, $out)
Write-Host ('runs in study: ' + $total + '   already done: ' + ($total - $keep) + '   left in CN_resume.script: ' + $keep)
Write-Host ('written: ' + $dst)
