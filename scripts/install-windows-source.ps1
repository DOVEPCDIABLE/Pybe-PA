$ErrorActionPreference = 'Stop'
$dest = if ($env:PYBE_INSTALL_DIR) { $env:PYBE_INSTALL_DIR } else { Join-Path $HOME 'Pybe-PA' }
if (Test-Path $dest) { throw "Install folder already exists: $dest. Use its launch script, or choose another PYBE_INSTALL_DIR." }
if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw 'Install Python 3.9+ with the Python launcher from https://www.python.org/downloads/windows/, then rerun.' }
& py -3 -c 'import sys; assert sys.version_info >= (3,9), "Python 3.9+ required"'
if ($LASTEXITCODE -ne 0) { throw 'Python 3.9+ is required.' }
$temp = Join-Path ([System.IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $temp | Out-Null
try {
    Invoke-WebRequest -UseBasicParsing 'https://github.com/DOVEPCDIABLE/Pybe-PA/archive/refs/heads/main.zip' -OutFile "$temp\source.zip"
    Expand-Archive "$temp\source.zip" -DestinationPath "$temp\source"
    Move-Item "$temp\source\Pybe-PA-main" $dest
} finally { Remove-Item -Recurse -Force $temp }
& py -3 -m venv "$dest\.venv"
if ($LASTEXITCODE -ne 0) { throw 'Could not create the desktop environment.' }
& "$dest\.venv\Scripts\python.exe" -m pip install "$dest[desktop]"
if ($LASTEXITCODE -ne 0) { throw 'Could not install desktop dependencies.' }
& "$dest\scripts\launch-windows.cmd"
