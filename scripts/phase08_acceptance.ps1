[CmdletBinding()]
param(
    [ValidateSet('Fast', 'Full', 'Security', 'Native')][string]$Mode = 'Fast',
    [string]$EvidenceDirectory,
    [string]$PythonAudit,
    [string]$Serial,
    [string]$Apk
)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$python = Join-Path $root '.venv/Scripts/python.exe'
$priorBrowserEvidence = $env:PLANTIQ_WEB_EVIDENCE

function Invoke-Check {
    param([string]$Command, [string[]]$Arguments)
    & $Command @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Command returned exit code $LASTEXITCODE"
    }
}

Push-Location $root
try {
    if ($Mode -eq 'Native') {
        if (-not $Serial -or -not $Apk) { throw 'Supply the authorized Android serial and APK path.' }
        $adb = Join-Path $env:LOCALAPPDATA 'Android/Sdk/platform-tools/adb.exe'
        $resolvedApk = (Resolve-Path -LiteralPath $Apk).Path
        Invoke-Check $adb @('-s', $Serial, 'install', '-r', $resolvedApk)
        Invoke-Check $adb @('-s', $Serial, 'shell', 'am', 'start', '-W', '-n', 'com.plantiq.app/.MainActivity')
        Get-FileHash -LiteralPath $resolvedApk -Algorithm SHA256
        Write-Output 'Startup command completed. Verify login, monitoring, export and watering on the selected device.'
        return
    }
    if ($Mode -eq 'Security') {
        if (-not $PythonAudit) { throw 'Supply a pip-audit executable from an isolated audit environment.' }
        $priorAuditPython = $env:PIPAPI_PYTHON_LOCATION
        $env:PIPAPI_PYTHON_LOCATION = $python
        try {
            Invoke-Check $PythonAudit @()
        } finally {
            $env:PIPAPI_PYTHON_LOCATION = $priorAuditPython
        }
        Push-Location 'apps/mobile'
        try {
            Invoke-Check 'npm' @('audit')
        } finally {
            Pop-Location
        }
        return
    }
    Invoke-Check $python @('scripts/check_foundation.py')
    Invoke-Check $python @('-m', 'pip', 'check')
    Invoke-Check 'npm' @('--prefix', 'apps/web', 'test')
    foreach ($task in @('typecheck', 'lint', 'test')) {
        Invoke-Check 'npm' @('--prefix', 'apps/mobile', 'run', $task)
    }
    if ($Mode -eq 'Fast') { return }

    Invoke-Check $python @('-m', 'unittest', 'discover', '-s', 'tests', '-v')
    foreach ($browserTest in @('browser', 'browser_phase04', 'browser_phase05', 'browser_phase06', 'browser_phase08')) {
        if ($EvidenceDirectory) {
            $folder = Join-Path $EvidenceDirectory $browserTest
            $env:PLANTIQ_WEB_EVIDENCE = (New-Item -ItemType Directory -Force $folder).FullName
        }
        Invoke-Check $python @("apps/web/tests/$browserTest.py")
    }
    Invoke-Check $python @('scripts/check_foundation.py')
} finally {
    if ($EvidenceDirectory) { $env:PLANTIQ_WEB_EVIDENCE = $priorBrowserEvidence }
    Pop-Location
}
