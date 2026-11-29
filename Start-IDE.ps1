param([switch]$Check)
$ErrorActionPreference = 'Stop'
$projectPython = Join-Path $PSScriptRoot '.venv311\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $projectPython)) {
    throw 'Project Python environment .venv311 is missing. Follow docs/IDE_USER_GUIDE.md; this launcher does not install dependencies.'
}
Push-Location -LiteralPath $PSScriptRoot
try {
    if ($Check) { & $projectPython -m hardware_dsl_ide --check }
    else { & $projectPython -m hardware_dsl_ide }
    $projectExitCode = $LASTEXITCODE
} finally { Pop-Location }
exit $projectExitCode
