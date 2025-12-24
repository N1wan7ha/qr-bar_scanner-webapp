$ErrorActionPreference = 'Stop'

# Run from anywhere
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = (Resolve-Path (Join-Path $ScriptDir '..')).Path
$VenvPython = Join-Path $ProjectRoot '.venv\Scripts\python.exe'

if (-not (Test-Path $VenvPython)) {
  Write-Host 'Creating venv at .venv ...'
  python -m venv (Join-Path $ProjectRoot '.venv')
}

Write-Host 'Installing dependencies ...'
& $VenvPython -m pip --version | Out-Null
if ($LASTEXITCODE -ne 0) {
  Write-Host 'Bootstrapping pip (ensurepip) ...'
  & $VenvPython -m ensurepip --upgrade
  if ($LASTEXITCODE -ne 0) {
    throw 'Failed to bootstrap pip via ensurepip. Your base Python installation may be missing ensurepip.'
  }
}

& $VenvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw 'Failed to upgrade pip.' }

& $VenvPython -m pip install -r (Join-Path $ProjectRoot 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'Failed to install requirements.' }

Write-Host 'Starting webapp ...'
Write-Host 'Open: http://127.0.0.1:5000'
& $VenvPython (Join-Path $ProjectRoot 'app.py')
