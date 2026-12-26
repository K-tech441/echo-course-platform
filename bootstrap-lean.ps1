param(
  [string]$LeanProject = "$env:USERPROFILE\echo-lean\munkres_lean",
  [string]$Mathlib = "",
  [string]$Lake = "lake",
  [string]$Python = ""
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Content = Join-Path $Root "content"

function Find-Python {
  if ($Python) { return $Python }
  $candidates = @()
  if ($env:DSH_PYTHON) { $candidates += $env:DSH_PYTHON }
  $candidates += @(
    "$env:USERPROFILE\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe",
    "D:\dsh\resources\runtime\primary-runtime\dependencies\python\python.exe"
  )
  foreach ($p in $candidates) { if ($p -and (Test-Path $p)) { return $p } }
  $cmd = Get-Command python -ErrorAction SilentlyContinue
  if ($cmd) { return $cmd.Source }
  throw "找不到 Python；请传 -Python。"
}

if (-not $Mathlib) { $Mathlib = Join-Path $LeanProject ".lake\packages\mathlib" }
if (-not (Test-Path $LeanProject)) {
  Write-Host "[Echo] 未找到 Lean 工程：$LeanProject"
  Write-Host "[Echo] Lean/Mathlib 体积约 10.2 GB，不随 release 分发。"
  Write-Host "[Echo] 官方安装入口："
  Write-Host "  elan:     https://github.com/leanprover/elan"
  Write-Host "  Lean:     https://github.com/leanprover/lean4/releases/tag/v4.35.0"
  Write-Host "  Mathlib:  https://github.com/leanprover-community/mathlib4"
  Write-Host "[Echo] 安装后重现运行："
  Write-Host "  .\bootstrap-lean.ps1 -LeanProject <你的 Lean 工程> -Mathlib <mathlib 目录>"
  exit 1
}
if (-not (Test-Path $Mathlib)) {
  Write-Host "[Echo] 未找到 Mathlib：$Mathlib"
  Write-Host "[Echo] Mathlib 官方入口：https://github.com/leanprover-community/mathlib4"
  Write-Host "[Echo] 建议检出 v4.35.0；安装后重现运行本脚本。"
  exit 1
}
$py = Find-Python
& $py (Join-Path $Content "tools\set_lean_paths.py") --content $Content --lean-project $LeanProject --mathlib $Mathlib --lake $Lake
if ($LASTEXITCODE -ne 0) { throw "set_lean_paths failed" }
Write-Host "[Echo] 路径已写入 pack manifests。"
Write-Host "[Echo] 建议设置用户环境变量后重启 DSH："
Write-Host "  ECHO_MATHLIB=$Mathlib"
Write-Host "  ECHO_LEAN_PROJECT=$LeanProject"
