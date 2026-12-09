$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$edge = Join-Path ${env:ProgramFiles(x86)} 'Microsoft\Edge\Application\msedge.exe'
$profile = Join-Path $PSScriptRoot '.edge-profile'
$address = '127.0.0.1:8000'
$url = "http://$address/"

function Test-DashboardReady {
    try {
        $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 2
        return $response.Content -match '<title>Sign in \| Recipe Dashboard</title>'
    } catch {
        return $false
    }
}

function Get-DashboardWindow {
    $profileArgument = '--user-data-dir="' + $profile + '"'
    Get-CimInstance Win32_Process -Filter "Name = 'msedge.exe'" |
        Where-Object { $_.CommandLine -and $_.CommandLine.Contains($profileArgument) -and
            $_.CommandLine -notmatch '\s--type=' } |
        ForEach-Object { Get-Process -Id $_.ProcessId -ErrorAction SilentlyContinue } |
        Where-Object { $_.MainWindowHandle -ne [IntPtr]::Zero }
}

if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    throw 'Create the project .venv and install requirements.txt first. See README.md.'
}

if (-not (Test-Path -LiteralPath $edge -PathType Leaf)) {
    throw 'Microsoft Edge is required to open the dedicated Recipe Dashboard window.'
}

if ((Test-DashboardReady) -or (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue)) {
    throw 'Port 8000 is already in use. Close the existing Recipe Dashboard window or stop the manually started server first.'
}

$server = $null
try {
    $server = Start-Process -FilePath $python -ArgumentList @(
        '-B', 'manage.py', 'runserver', $address, '--noreload', '--settings=config.settings'
    ) -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru

    $ready = $false
    for ($attempt = 0; $attempt -lt 20 -and -not $server.HasExited; $attempt++) {
        if (Test-DashboardReady) {
            $ready = $true
            break
        }
        Start-Sleep -Milliseconds 250
    }
    if (-not $ready) {
        throw 'Recipe Dashboard did not respond. Run python manage.py runserver from the project folder to diagnose startup.'
    }

    # A separate Edge process lets this launcher follow the app window's lifetime.
    Start-Process -FilePath $edge -ArgumentList @(
        "--user-data-dir=`"$profile`"", "--app=$url",
        '--no-first-run', '--disable-background-mode', '--disable-extensions'
    )
    $window = $null
    for ($attempt = 0; $attempt -lt 40 -and -not $window; $attempt++) {
        $window = Get-DashboardWindow
        if (-not $window) { Start-Sleep -Milliseconds 250 }
    }
    if (-not $window) { throw 'The dedicated Recipe Dashboard window did not open.' }
    do {
        Start-Sleep -Milliseconds 500
    } while ((Get-DashboardWindow) -and -not $server.HasExited)
} finally {
    if ($server -and -not $server.HasExited) {
        # The Windows venv launcher can start a child Python process.
        taskkill.exe /PID $server.Id /T /F | Out-Null
    }
}
