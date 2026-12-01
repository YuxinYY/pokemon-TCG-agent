# Run the project's Kaggle CLI without changing the global Python environment.
# Example: .\kaggle.ps1 competitions files
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$projectRoot = $PSScriptRoot
$projectConfig = Get-Content -Raw -LiteralPath (Join-Path $projectRoot 'competition.json') | ConvertFrom-Json
$env:KAGGLE_COMPETITION = $projectConfig.slug
$cliPath = Join-Path $projectRoot '.venv\Scripts\kaggle.exe'
if (-not (Test-Path -LiteralPath $cliPath)) {
    throw 'Project CLI is missing. Install requirements.txt in .venv first.'
}
& $cliPath @args
exit $LASTEXITCODE
