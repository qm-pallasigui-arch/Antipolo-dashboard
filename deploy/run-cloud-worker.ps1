# Run in PowerShell from the repository. Secrets are read as data, never evaluated.
param(
    [string]$EnvFile = (Join-Path $PSScriptRoot '.env'),
    [switch]$CheckOnly
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot '.venv/Scripts/python.exe'
$allowed = @('MONTHLY_DATABASE_URL', 'MONTHLY_DATABASE_SCHEMA', 'MONTHLY_SECRET_KEY',
    'MONTHLY_COOKIE_SECURE', 'PROTOTYPE_MODE', 'DASH_DEBUG', 'PORT', 'LOG_LEVEL',
    'PYTHONUNBUFFERED', 'PROTOTYPE_CONFIG_PATH', 'MPLCONFIGDIR')
$settings = @{}
$previous = @{}
$changedLocation = $false
try {
    if (!(Test-Path -LiteralPath $EnvFile -PathType Leaf)) {
        throw 'Configure the private deploy/.env file first. Do not paste credentials into chat.'
    }
    foreach ($line in [IO.File]::ReadAllLines((Resolve-Path -LiteralPath $EnvFile).Path)) {
        if ([string]::IsNullOrWhiteSpace($line) -or $line.TrimStart().StartsWith('#')) { continue }
        $parts = $line -split '=', 2
        if ($parts.Count -ne 2 -or $parts[0] -notin $allowed -or $settings.ContainsKey($parts[0])) {
            throw 'Invalid or duplicate setting in the private environment file. Use deploy/.env.example.'
        }
        $settings[$parts[0]] = $parts[1]
    }
    foreach ($key in @('MONTHLY_DATABASE_URL', 'MONTHLY_SECRET_KEY', 'MONTHLY_DATABASE_SCHEMA')) {
        if (!$settings.ContainsKey($key)) { throw 'The private environment file is missing a required cloud setting.' }
    }
    foreach ($key in $settings.Keys) {
        $previous[$key] = [Environment]::GetEnvironmentVariable($key, 'Process')
        [Environment]::SetEnvironmentVariable($key, $settings[$key], 'Process')
    }
    Push-Location -LiteralPath $projectRoot
    $changedLocation = $true
    & $python -m dashboard.monthly.deployment --check-database --require-existing-schema
    if ($LASTEXITCODE -ne 0) { throw 'Cloud preflight failed. No worker was started.' }
    if (!$CheckOnly) {
        Write-Host 'Starting the Supabase forecast worker. Keep this computer awake and online. Ctrl+C stops it.'
        & $python -m dashboard.monthly.worker
        if ($LASTEXITCODE -ne 0) { throw 'Worker stopped with an error. Inspect its local logs.' }
    }
} finally {
    if ($changedLocation) { Pop-Location }
    foreach ($key in $previous.Keys) {
        [Environment]::SetEnvironmentVariable($key, $previous[$key], 'Process')
    }
    $settings.Clear()
}
