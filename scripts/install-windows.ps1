$ErrorActionPreference = 'Stop'
$dest = if ($env:PYBE_INSTALL_DIR) { $env:PYBE_INSTALL_DIR } else { Join-Path $HOME 'Pybe-PA' }
if (Test-Path $dest) { throw "Install folder already exists: $dest. Open your existing Pybe-PA.exe, or select a new PYBE_INSTALL_DIR." }
$release = 'https://github.com/DOVEPCDIABLE/Pybe-PA/releases/download/desktop-preview'
$temp = Join-Path ([System.IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $temp | Out-Null
try {
    Write-Host 'Downloading the Pybe desktop application (Python is included)...'
    Invoke-WebRequest -UseBasicParsing "$release/Pybe-PA-Windows-x64.exe" -OutFile "$temp\Pybe-PA.exe"
    Invoke-WebRequest -UseBasicParsing "$release/Pybe-PA-Windows-x64.exe.sha256" -OutFile "$temp\checksum.txt"
    $expected = ((Get-Content "$temp\checksum.txt" -Raw).Trim() -split '\s+')[0]
    $actual = (Get-FileHash "$temp\Pybe-PA.exe" -Algorithm SHA256).Hash
    if ($expected -notmatch '^[a-fA-F0-9]{64}$' -or $actual -ine $expected) { throw 'Download checksum mismatch. Please retry the installation.' }
    New-Item -ItemType Directory -Path $dest | Out-Null
    Move-Item "$temp\Pybe-PA.exe" "$dest\Pybe-PA.exe"
} catch {
    throw "Pybe installation failed: $($_.Exception.Message). Check the desktop-preview release at https://github.com/DOVEPCDIABLE/Pybe-PA/releases ."
} finally {
    Remove-Item -Recurse -Force $temp
}
try {
    $desktop = [Environment]::GetFolderPath('Desktop')
    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut((Join-Path $desktop 'Pybe PA.lnk'))
    $shortcut.TargetPath = "$dest\Pybe-PA.exe"
    $shortcut.WorkingDirectory = $dest
    $shortcut.Save()
} catch { Write-Host 'Desktop shortcut could not be created. You can launch Pybe-PA.exe directly.' }
Write-Host "Installed to $dest. Pybe will guide you through Ollama, Yogurt and local model setup."
Start-Process "$dest\Pybe-PA.exe"
