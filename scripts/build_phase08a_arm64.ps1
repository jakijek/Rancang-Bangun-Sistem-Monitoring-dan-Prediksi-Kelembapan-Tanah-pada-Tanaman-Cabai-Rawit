[CmdletBinding()]
param(
    [Parameter(Mandatory)][uri]$ApiOrigin,
    [string]$GradleInitScript,
    [string]$CompilerJdk,
    [string]$LocalhostCertificate,
    [switch]$Offline
)

$ErrorActionPreference = 'Stop'
if (-not $ApiOrigin.IsAbsoluteUri -or $ApiOrigin.Scheme -ne 'https' -or $ApiOrigin.UserInfo -or
    $ApiOrigin.AbsolutePath -ne '/' -or $ApiOrigin.Query -or $ApiOrigin.Fragment) {
    throw 'Supply an HTTPS origin without credentials, path, query or fragment.'
}
if ($LocalhostCertificate -and $ApiOrigin.Host -ne 'localhost') {
    throw 'A fixture certificate is allowed only for the localhost test origin.'
}
$root = Split-Path $PSScriptRoot -Parent
$android = Join-Path $root 'apps/mobile/android'
$release = Join-Path $android 'app/build/outputs/apk/release'
$apk = Join-Path $release 'app-release.apk'
$outputMetadata = Join-Path $release 'output-metadata.json'
$manifest = Join-Path $android 'app/src/main/AndroidManifest.xml'
$network = Join-Path $android 'app/src/main/res/xml/plantiq_internal_loopback.xml'
$anchor = Join-Path $android 'app/src/main/res/raw/plantiq_internal_loopback_ca.crt'
$previousManifest = $null
$previousApk = $null
$previousMetadata = $null
$createdResources = $false
$priorOrigin = $env:EXPO_PUBLIC_API_BASE_URL
$priorNodeEnv = $env:NODE_ENV
$priorDotenv = $env:EXPO_NO_DOTENV

Push-Location $android
try {
    if (Test-Path -LiteralPath $apk) { $previousApk = [IO.File]::ReadAllBytes($apk) }
    if (Test-Path -LiteralPath $outputMetadata) { $previousMetadata = [IO.File]::ReadAllBytes($outputMetadata) }
    if ($LocalhostCertificate) {
        $publicCertificate = Get-Content -LiteralPath $LocalhostCertificate -Raw
        if ($publicCertificate -notmatch '\A\s*-----BEGIN CERTIFICATE-----\s+[A-Za-z0-9+/=\s]+-----END CERTIFICATE-----\s*\z') {
            throw 'Expected one public certificate in PEM format.'
        }
        if ((Test-Path -LiteralPath $network) -or (Test-Path -LiteralPath $anchor)) {
            throw 'Internal resource names already in use.'
        }
        $previousManifest = [IO.File]::ReadAllBytes($manifest)
        $xml = [Text.Encoding]::UTF8.GetString($previousManifest)
        $cleartext = 'android:usesCleartextTraffic="false"'
        if ($xml.Contains('android:networkSecurityConfig') -or -not $xml.Contains($cleartext)) {
            throw 'Review the generated Android manifest before adding localhost trust.'
        }
        $createdResources = $true
        New-Item -Force -ItemType Directory (Split-Path $anchor -Parent), (Split-Path $network -Parent) | Out-Null
        [IO.File]::WriteAllText($anchor, $publicCertificate)
        [IO.File]::WriteAllText($network, @'
<network-security-config>
  <base-config cleartextTrafficPermitted="false">
    <trust-anchors><certificates src="system"/></trust-anchors>
  </base-config>
  <domain-config cleartextTrafficPermitted="false">
    <domain includeSubdomains="false">localhost</domain>
    <trust-anchors><certificates src="@raw/plantiq_internal_loopback_ca"/></trust-anchors>
  </domain-config>
</network-security-config>
'@)
        [IO.File]::WriteAllText($manifest, $xml.Replace($cleartext,
            $cleartext + ' android:networkSecurityConfig="@xml/plantiq_internal_loopback"'))
    }
    $env:EXPO_PUBLIC_API_BASE_URL = $ApiOrigin.GetLeftPart([UriPartial]::Authority)
    $env:NODE_ENV = 'production'
    $env:EXPO_NO_DOTENV = '1'
    $options = @(':app:assembleRelease', '-PreactNativeArchitectures=arm64-v8a',
        '-Pandroid.builder.sdkDownload=false', '-Porg.gradle.java.installations.auto-download=false',
        '--max-workers=1', '--console=plain')
    if ($Offline) { $options += '--offline' }
    if ($GradleInitScript) { $options += @('-I', (Resolve-Path -LiteralPath $GradleInitScript).Path) }
    if ($CompilerJdk) {
        $options += '-Porg.gradle.java.installations.paths=' + (Resolve-Path -LiteralPath $CompilerJdk).Path
    }
    $ErrorActionPreference = 'Continue'
    .\gradlew.bat @options
    $result = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    if ($result -ne 0) { throw "Gradle failed with exit code $result" }
    $destination = Join-Path $android 'app/build/outputs/apk/internal-arm64'
    New-Item -ItemType Directory -Force $destination | Out-Null
    $artifact = Join-Path $destination 'PlantIQ-internal-arm64.apk'
    Copy-Item -LiteralPath $apk -Destination $artifact
    Get-FileHash -LiteralPath $artifact -Algorithm SHA256
} finally {
    if ($createdResources) {
        [IO.File]::WriteAllBytes($manifest, $previousManifest)
        foreach ($resource in @($network, $anchor)) {
            if (Test-Path -LiteralPath $resource) { Remove-Item -LiteralPath $resource }
        }
    }
    if ($null -ne $previousApk) { [IO.File]::WriteAllBytes($apk, $previousApk) }
    if ($null -ne $previousMetadata) { [IO.File]::WriteAllBytes($outputMetadata, $previousMetadata) }
    $env:EXPO_PUBLIC_API_BASE_URL = $priorOrigin
    $env:NODE_ENV = $priorNodeEnv
    $env:EXPO_NO_DOTENV = $priorDotenv
    Pop-Location
}
