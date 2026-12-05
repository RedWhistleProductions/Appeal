param([string]$Version = (Get-Content "$PSScriptRoot\..\..\VERSION" -Raw).Trim())
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path -LiteralPath "$PSScriptRoot\..\..").Path
Push-Location -LiteralPath $Root
try {
    make -f Makefile
    if ($LASTEXITCODE -ne 0) { throw "Appeal build failed" }
    python Packaging/Build_Packages.py
    if ($LASTEXITCODE -ne 0) { throw "Package staging failed" }
} finally { Pop-Location }
