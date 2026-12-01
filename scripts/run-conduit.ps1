# Starts the Conduit API (Day 2, D2.2) on http://localhost:5050
# Needs the .NET 10.0.4xx SDK installed in the user folder (see notes/day02.md).

$repo   = Join-Path $PSScriptRoot '..\apps\aspnetcore-realworld-example-app'
$dotnet = Join-Path $env:LOCALAPPDATA 'Microsoft\dotnet\dotnet.exe'
$keyFile = Join-Path $repo '.jwt-signing-key'

# Conduit refuses to start without its own random signing key. Create it once and reuse it.
if (-not (Test-Path $keyFile)) {
    $bytes = New-Object byte[] 32
    [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    [IO.File]::WriteAllText($keyFile, [Convert]::ToBase64String($bytes))
}

$env:Jwt__SigningKey = (Get-Content $keyFile -Raw).Trim()
$env:DOTNET_ROOT = Split-Path $dotnet
# Port 5000 (the default) is used by eShopOnWeb, so use the port from the Conduit readme.
$env:ASPNETCORE_URLS = 'http://localhost:5050'

Set-Location (Join-Path $repo 'src\Conduit')
& $dotnet run
