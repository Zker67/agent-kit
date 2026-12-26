param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet('android-local', 'android', 'pinky')]
    [string]$Route,
    [Parameter(Position = 1)]
    [string]$Serial
)

if ($Serial -and $Route -ne 'android') { throw 'Only android accepts a serial.' }
if ($Route -eq 'pinky') {
    $pinky = Join-Path $env:LOCALAPPDATA 'Programs\Pinky\Pinky.exe'
    if (-not (Test-Path -LiteralPath $pinky -PathType Leaf)) { 'pinky=missing'; exit 1 }
    & $pinky devices
    exit $LASTEXITCODE
}

if (-not (Get-Command android -CommandType Application -ErrorAction SilentlyContinue)) {
    'android=missing'
    exit 1
}
$rc = Join-Path $env:USERPROFILE '.androidrc'
if ((Test-Path -LiteralPath $rc -PathType Leaf) -and
    (Get-Content -LiteralPath $rc -Encoding UTF8 -ErrorAction Stop) -ccontains '--no-metrics') {
    'metrics=configured'
} else {
    'metrics=use-flag'
}
android --no-metrics -V
if ($LASTEXITCODE -ne 0) { 'android=failed'; exit 1 }
if ($Route -eq 'android-local') { exit 0 }

if (-not (Get-Command adb -CommandType Application -ErrorAction SilentlyContinue)) {
    'adb=missing'
    exit 1
}
$listing = adb devices -l
if ($LASTEXITCODE -ne 0) { 'adb=failed'; exit 1 }
$listing
$count = 0
$selected = $null
foreach ($line in $listing) {
    if ($line -match '^List of devices attached' -or $line -notmatch '^(\S+)\s+(\S+)') { continue }
    $count++
    if ($Matches[2] -ceq 'device' -and (-not $Serial -or $Serial -ceq $Matches[1])) {
        $selected = $Matches[1]
    }
}
if (-not $count) { 'device=none'; exit 1 }
if (-not $Serial -and $count -gt 1) { 'device=select'; exit 1 }
if (-not $selected) { 'device=unavailable'; exit 1 }

$result = adb -s $selected shell pm path com.android.cli.interact.instrumentation 2>&1
if ($LASTEXITCODE -eq 0 -and ($result -match '^package:')) {
    'helper=present'
} elseif ($LASTEXITCODE -in 0, 1 -and -not $result) {
    'helper=missing'
} else {
    'helper=failed'
    exit 1
}
exit 0
