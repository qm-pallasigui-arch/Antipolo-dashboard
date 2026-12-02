# Configure local cloud credentials without printing them or changing the database.
param([switch]$UpdatePassword)
$ErrorActionPreference = 'Stop'

function Resolve-SessionPoolerUri {
    param([string]$Connection, [AllowNull()][string]$Password)
    $candidate = $Connection.Trim().Trim('"').Trim("'")
    if (!$candidate -or $candidate -match '[\r\n]') {
        return @{ Error = 'Paste one complete PostgreSQL URI from Connect, not a command or separate fields.' }
    }
    if ($candidate -notmatch '^postgres(?:ql)?://') {
        return @{ Error = 'This is not a PostgreSQL URI. In Connect, choose URI and Session pooler; do not use the project HTTPS URL or an API key.' }
    }
    $placeholder = [regex]::Match($candidate, '\[YOUR[-_](?:DATABASE[-_])?PASSWORD\]', 'IgnoreCase')
    if ($placeholder.Success) {
        if ([string]::IsNullOrEmpty($Password)) { return @{ NeedsPassword = $true } }
        $candidate = $candidate.Replace($placeholder.Value, [Uri]::EscapeDataString($Password))
    }
    $parsed = $null
    if (![Uri]::TryCreate($candidate, [UriKind]::Absolute, [ref]$parsed)) {
        return @{ Error = 'The URI cannot be parsed. Copy it again with [YOUR-PASSWORD] unchanged; the next prompt handles the password.' }
    }
    if ($parsed.Host -notlike '*.pooler.supabase.com' -or $parsed.Port -ne 5432) {
        return @{ Error = 'Choose Session pooler on port 5432 in Supabase Connect. Direct database URLs and transaction pooler port 6543 are not accepted by this helper.' }
    }
    $credentials = $parsed.UserInfo -split ':', 2
    if ($credentials.Count -ne 2 -or [string]::IsNullOrEmpty($credentials[1])) {
        return @{ Error = 'The URI needs a username and password. Copy the complete URI with [YOUR-PASSWORD] unchanged.' }
    }
    if ([Uri]::UnescapeDataString($credentials[0]) -notmatch '^[a-zA-Z0-9_]+\.vhmxfxbodhqrbaeumlxi$') {
        return @{ Error = 'This connection belongs to a different project. Open Connect for project vhmxfxbodhqrbaeumlxi.' }
    }
    if ($parsed.AbsolutePath -ne '/postgres') {
        return @{ Error = 'The database path must be /postgres. Copy the complete Session pooler URI from Connect.' }
    }
    if ($parsed.Fragment -or $candidate -match '[\[\]\s]' -or $candidate -match '%(?![0-9a-fA-F]{2})') {
        return @{ Error = 'The URI contains an unencoded character or placeholder. Copy it with [YOUR-PASSWORD] unchanged and enter the raw password at the separate hidden prompt.' }
    }
    return @{ Connection = $candidate }
}

function Read-PrivateValue {
    param([string]$Prompt)
    $secure = Read-Host $Prompt -AsSecureString
    $pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
    try { return [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer) }
    finally {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer)
        $secure.Dispose()
    }
}

$destination = Join-Path $PSScriptRoot '.env'
$projectRoot = Split-Path -Parent $PSScriptRoot
$safeFailure = 'The setup could not start. Check that the project folder is accessible.'
$connection = $null
$rawPassword = $null
$signingKey = $null
$contents = $null
$resolved = $null
$existingLines = $null
$temporary = $null
try {
    $safeFailure = 'deploy/.env already exists. It was not overwritten; return to Codex to validate it.'
    if ((Test-Path -LiteralPath $destination) -and !$UpdatePassword) { throw 'Setup stopped' }
    Write-Host 'Supabase project: vhmxfxbodhqrbaeumlxi'
    if ($UpdatePassword) {
        $safeFailure = 'The existing deploy/.env cannot be read or has an invalid database setting. No settings were changed.'
        $existingLines = [IO.File]::ReadAllLines($destination)
        $databaseLines = @($existingLines | Where-Object { $_.StartsWith('MONTHLY_DATABASE_URL=') })
        if ($databaseLines.Count -ne 1) { throw 'Setup stopped' }
        $old = Resolve-SessionPoolerUri -Connection ($databaseLines[0] -split '=', 2)[1]
        if (!$old.Connection) { throw 'Setup stopped' }
        $oldUri = [Uri]$old.Connection
        $username = ($oldUri.UserInfo -split ':', 2)[0]
        $connection = $oldUri.Scheme + '://' + $username + ':[YOUR-DATABASE-PASSWORD]@' + $oldUri.Host + ':' + $oldUri.Port + $oldUri.PathAndQuery
        $old = $null
        $oldUri = $null
        Write-Host 'Updating only the saved database password. All other settings will be preserved.'
    } else {
        Write-Host 'In Connect, select URI and Session pooler (port 5432).'
        Write-Host 'Copy the complete URI. Leave [YOUR-DATABASE-PASSWORD] or [YOUR-PASSWORD] unchanged.'
        Write-Host 'Both connection and password inputs are hidden. No database changes are made.'
        $safeFailure = 'The hidden connection prompt could not be read. Run this script in an interactive PowerShell window.'
        $connection = Read-PrivateValue 'Paste the Session pooler URI'
    }
    $safeFailure = 'The URI could not be processed. Copy it with [YOUR-PASSWORD] unchanged from the Connect panel.'
    $resolved = Resolve-SessionPoolerUri -Connection $connection
    if ($resolved.NeedsPassword) {
        $rawPassword = Read-PrivateValue 'Database password (plain password, not URL-encoded)'
        $safeFailure = 'The database password was empty. Enter the database password at the hidden prompt.'
        if ([string]::IsNullOrEmpty($rawPassword)) { throw 'Setup stopped' }
        $resolved = Resolve-SessionPoolerUri -Connection $connection -Password $rawPassword
        $rawPassword = $null
    }
    if ($resolved.Error) {
        $safeFailure = $resolved.Error
        throw 'Setup stopped'
    }
    if ($UpdatePassword) {
        $contents = (($existingLines | ForEach-Object {
            if ($_.StartsWith('MONTHLY_DATABASE_URL=')) { 'MONTHLY_DATABASE_URL=' + $resolved.Connection }
            else { $_ }
        }) -join "`n") + "`n"
    } else {
        $safeFailure = 'The existing .monthly/session.key could not be read. Return to Codex; do not generate a replacement key.'
        $signingKey = [IO.File]::ReadAllText((Join-Path $projectRoot '.monthly/session.key')).Trim()
        if ($signingKey.Length -lt 32 -or $signingKey -match '[\r\n]') { throw 'Setup stopped' }
        $contents = "MONTHLY_DATABASE_URL=$($resolved.Connection)`nMONTHLY_DATABASE_SCHEMA=antipolo_app`nMONTHLY_SECRET_KEY=$signingKey`nMONTHLY_COOKIE_SECURE=1`nPROTOTYPE_MODE=true`nDASH_DEBUG=false`nPORT=8050`nLOG_LEVEL=INFO`nPYTHONUNBUFFERED=1`n"
    }
    $safeFailure = 'Could not save deploy/.env. Check folder write access or whether the file already exists. No existing file was overwritten.'
    $bytes = [Text.Encoding]::UTF8.GetBytes($contents)
    $writePath = $destination
    if ($UpdatePassword) {
        $temporary = Join-Path $PSScriptRoot ('.env.' + [Guid]::NewGuid().ToString('N') + '.tmp')
        $writePath = $temporary
    }
    $stream = [IO.File]::Open($writePath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
    try { $stream.Write($bytes, 0, $bytes.Length) } finally { $stream.Dispose(); [Array]::Clear($bytes, 0, $bytes.Length) }
    if ($UpdatePassword) { [IO.File]::Replace($temporary, $destination, [NullString]::Value) }
    Write-Host 'Saved privately to deploy/.env. Connection authentication has not been tested yet. Return to Codex for validation.'
} catch {
    # Do not print exception objects: parsers and file errors may embed private values.
    Write-Host ('Setup stopped: ' + $safeFailure)
} finally {
    $connection = $null
    $rawPassword = $null
    $signingKey = $null
    $contents = $null
    $resolved = $null
    $existingLines = $null
    $databaseLines = $null
    if ($temporary -and (Test-Path -LiteralPath $temporary)) { Remove-Item -LiteralPath $temporary -Force }
}
Read-Host 'Press Enter to close' | Out-Null
