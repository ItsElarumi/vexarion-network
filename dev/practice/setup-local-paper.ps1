# VEXARION local Practice prototype bootstrap
# Creates a private test server under the current user's profile.
# Does not install Java, accept the Minecraft EULA, install plugins, or open firewall ports.

$ErrorActionPreference = "Stop"
$Version = "26.3"
$Root = Join-Path $env:USERPROFILE "VEXARION-DEV\practice-$Version"
$JarPath = Join-Path $Root "paper.jar"

Write-Host "VEXARION Practice prototype - Paper $Version" -ForegroundColor Cyan
Write-Host "Target directory: $Root"

$java = Get-Command java -ErrorAction SilentlyContinue
if (-not $java) {
    throw "Java was not found. Install a trusted Java 25 JDK, reopen PowerShell, and run this script again. See https://docs.papermc.io/paper/getting-started/"
}

$javaVersion = (& java -version 2>&1 | Select-Object -First 1).ToString()
Write-Host "Detected runtime: $javaVersion"
if ($javaVersion -notmatch '"25\.') {
    throw "This prototype targets Java 25. Detected: $javaVersion. Install/select Java 25 before continuing."
}

if (Test-Path $Root) {
    $existingItems = @(Get-ChildItem -LiteralPath $Root -Force)
    if ($existingItems.Count -gt 0) {
        throw "The target directory already contains files. The script will not overwrite existing server data: $Root"
    }
} else {
    New-Item -ItemType Directory -Force -Path $Root | Out-Null
}

$headers = @{ "User-Agent" = "VEXARION-Practice-Prototype/1.0 (local development)" }
$api = "https://fill.papermc.io/v3/projects/paper/versions/$Version/builds"
Write-Host "Checking PaperMC for the latest stable Paper $Version build..."
$builds = Invoke-RestMethod -Uri $api -Headers $headers -Method Get
$build = $builds | Where-Object { $_.channel -eq "STABLE" } | Select-Object -First 1

if (-not $build) {
    throw "PaperMC did not return a stable Paper $Version build. No server files were downloaded."
}

$download = $build.downloads.'server:default'
if (-not $download.url -or -not $download.checksums.sha256) {
    throw "PaperMC response did not contain a download URL and SHA-256 checksum."
}

$tempJar = Join-Path $Root "paper.jar.download"
Write-Host "Downloading Paper build $($build.id)..."
Invoke-WebRequest -Uri $download.url -OutFile $tempJar -Headers $headers
$actualHash = (Get-FileHash -Path $tempJar -Algorithm SHA256).Hash.ToLowerInvariant()
$expectedHash = $download.checksums.sha256.ToLowerInvariant()

if ($actualHash -ne $expectedHash) {
    Remove-Item -Force $tempJar
    throw "SHA-256 verification failed. The downloaded file was deleted."
}

Move-Item -Path $tempJar -Destination $JarPath

@"
# VEXARION private local test server
# Read https://www.minecraft.net/eula before changing eula=false to eula=true.
eula=false
"@ | Set-Content -Encoding ASCII (Join-Path $Root "eula.txt")

@"
# VEXARION local-only development configuration
server-ip=127.0.0.1
server-port=25565
online-mode=true
max-players=4
view-distance=5
simulation-distance=4
spawn-protection=0
enable-rcon=false
enable-query=false
white-list=true
enforce-whitelist=true
motd=VEXARION DEV - PRIVATE TEST
"@ | Set-Content -Encoding ASCII (Join-Path $Root "server.properties")

@"
@echo off
cd /d "%~dp0"
java -Xms1G -Xmx2G -jar paper.jar --nogui
pause
"@ | Set-Content -Encoding ASCII (Join-Path $Root "start.bat")

@"
VEXARION LOCAL PRACTICE PROTOTYPE
Paper version: $Version
Paper build: $($build.id)
SHA-256: $actualHash

NEXT STEPS
1. Read https://www.minecraft.net/eula and the EULA file in this folder.
2. Only if you agree, change eula=false to eula=true.
3. Run start.bat.
4. Stop the server with 'stop' in its console.
5. Connect from Minecraft Java on this same PC using 127.0.0.1.
6. Keep this server private. Do not open ports or disable online-mode.

PLUGIN
No plugin has been installed. NexPractice is the leading candidate for disposable local testing only after its reproducible CI build succeeds and all required dependencies pass Paper 26.3 runtime checks. Do not use it on a shared world. PvP+ remains blocked for live/shared-world use pending its arena block-entity restoration and match-lifecycle issues.

This directory is disposable development data. It is not part of the Git repository.
"@ | Set-Content -Encoding UTF8 (Join-Path $Root "README-FIRST.txt")

Write-Host ""
Write-Host "Paper downloaded and SHA-256 verified." -ForegroundColor Green
Write-Host "Server directory: $Root"
Write-Host "EULA remains false. No server has been started."
Write-Host "Read README-FIRST.txt before proceeding."
