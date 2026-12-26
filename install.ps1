param(
  [string]$Profile = "$env:USERPROFILE\.dsh\profiles\desktop",
  [string]$Python = "",
  [switch]$SkipProfile,
  [switch]$Force
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

function Find-Python {
  $candidates = @()
  if ($env:DSH_PYTHON) { $candidates += $env:DSH_PYTHON }
  $candidates += @(
    "$env:USERPROFILE\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe",
    "D:\dsh\resources\runtime\primary-runtime\dependencies\python\python.exe",
    (Join-Path $env:ProgramFiles "Python312\python.exe")
  )
  foreach ($p in $candidates) {
    if ($p -and (Test-Path $p)) { return $p }
  }
  $cmd = Get-Command python -ErrorAction SilentlyContinue
  if ($cmd) { return $cmd.Source }
  throw "找不到 Python 3.12。请用 -Python 指定解释器路径。"
}

if (-not $Python) { $Python = Find-Python }
if (-not (Test-Path $Python)) { throw "Python 不存在：$Python" }
Write-Host "[Echo] Python: $Python"
Write-Host "[Echo] Profile: $Profile"
$argsList = @((Join-Path $Root "install.py"), "--profile", $Profile, "--python", $Python)
if ($SkipProfile) { $argsList += "--skip-profile" }
if ($Force) { $argsList += "--force" }
& $Python @argsList
if ($LASTEXITCODE -ne 0) { throw "Echo install failed with exit code $LASTEXITCODE" }
Write-Host "[Echo] 安装完成。请重启 DSH Desktop 或开关一次 Echo 插件。"
