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
if (Get-Command ollama -ErrorAction SilentlyContinue) {
    $ready = $false
    try { Invoke-RestMethod 'http://127.0.0.1:11434/api/tags' -TimeoutSec 3 | Out-Null; $ready = $true } catch {}
    if (-not $ready) { Start-Process -FilePath 'ollama' -ArgumentList 'serve' -WindowStyle Hidden }
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        try { Invoke-RestMethod 'http://127.0.0.1:11434/api/tags' -TimeoutSec 2 | Out-Null; $ready = $true; break } catch { Start-Sleep -Seconds 1 }
    }
    if ($ready) { & ollama pull qwen3:0.6b }
} else {
    Write-Host 'Install Ollama, then run: ollama pull qwen3:0.6b'
    Start-Process 'https://ollama.com/download/windows'
}
Write-Host "Installed to $dest. Launch again with scripts\launch-windows.cmd."
& "$dest\scripts\launch-windows.cmd"
