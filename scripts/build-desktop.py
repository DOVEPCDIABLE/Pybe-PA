"""Run on the target OS: python scripts/build-desktop.py"""
import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parent.parent
command = [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean', '--windowed',
           '--name', 'Pybe-PA', '--collect-all', 'webview', '--collect-data', 'pybe',
           '--hidden-import', 'bottle', '--paths', str(root)]
if sys.platform == 'win32':
    command += ['--onefile', '--hidden-import', 'win32file', '--hidden-import', 'win32event', '--hidden-import', 'pywintypes']
else:
    command += ['--onedir', '--osx-bundle-identifier', 'com.pybe.pa']
command += [str(root / 'desktop_entry.py')]
subprocess.run(command, cwd=root, check=True)
