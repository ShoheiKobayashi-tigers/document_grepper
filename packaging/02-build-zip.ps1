# Folder ZIP assembly for local verification. GitHub Releases is process 7.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
python -m pip install pyinstaller
python -m PyInstaller --noconfirm packaging/01-document_grepper.spec
$dist = Join-Path $root "dist/document_grepper"
if (-not (Test-Path $dist)) {
  throw "dist/document_grepper がありません。"
}
$licenseDir = Join-Path $dist "licenses"
New-Item -ItemType Directory -Force -Path $licenseDir | Out-Null
@"
Qt / PySide6 は LGPL です。
ZIP を展開したフォルダ内の DLL は、利用者が差し替えられます。
差し替え手順は配布工程で確定します。
"@ | Set-Content -Encoding utf8 (Join-Path $licenseDir "LGPL-NOTICE.txt")
$zip = Join-Path $root "dist/document_grepper.zip"
if (Test-Path $zip) { Remove-Item $zip }
Compress-Archive -Path $dist -DestinationPath $zip
Write-Output "wrote $zip"
