# One-time setup on Windows:  powershell -ExecutionPolicy Bypass -File setup_env.ps1
#
# PyBullet has no Windows package on PyPI, so .venv is a conda-forge environment
# (Python 3.9, the newest version qiBullet's Pepper installer supports).
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$tools = Join-Path $env:TEMP "ebmm"   # short path: some packages exceed MAX_PATH otherwise
$python = Join-Path $root ".venv\python.exe"

function Assert-Success($step) { if ($LASTEXITCODE -ne 0) { throw "$step failed" } }

New-Item -ItemType Directory -Force $tools | Out-Null
if (-not (Test-Path $python)) {
    $archive = Join-Path $tools "micromamba.tar.bz2"
    Invoke-WebRequest "https://micro.mamba.pm/api/micromamba/win-64/latest" -OutFile $archive
    & "$env:SystemRoot\System32\tar.exe" -xjf $archive -C $tools Library/bin/micromamba.exe
    $env:MAMBA_ROOT_PREFIX = $tools
    & "$tools\Library\bin\micromamba.exe" create -y -p "$root\.venv" -c conda-forge --override-channels python=3.9 pybullet "numpy<2" pip
    Assert-Success "Environment creation"
}

# Antivirus HTTPS scanning (e.g. Kaspersky) adds a root certificate to Windows that
# Python 3.9 does not read. Hand pip the roots Windows already trusts.
$pem = Join-Path $tools "windows-roots.pem"
Get-ChildItem Cert:\LocalMachine\Root, Cert:\CurrentUser\Root | ForEach-Object {
    "-----BEGIN CERTIFICATE-----`n" + [Convert]::ToBase64String($_.RawData, "InsertLineBreaks") + "`n-----END CERTIFICATE-----"
} | Set-Content -Encoding ascii $pem
$env:PIP_CERT = $pem

& $python -m pip install --no-deps qibullet==1.4.6
Assert-Success "qiBullet installation"
& $python -m pip install -r "$root\requirements.txt"
Assert-Success "Package installation"

# Pepper meshes: shows SoftBank Robotics' licence and asks you to accept it.
$env:PYTHONIOENCODING = "utf-8"   # the licence text breaks the default console encoding
& $python -c "from qibullet.tools import _check_resources_installed as ok, _install_resources as get; ok() or get()"
Write-Host "Done. Start with:  .\run.bat --scenario scenarios\demo.json"
