param(
    [ValidateSet('all', 'dsa', 'lld', 'hld')]
    [string]$Track = 'all',

    [string]$Path = '',

    [switch]$FailuresOnly,

    [switch]$Json
)

$cmdArgs = @('.agents/scripts/validate_repo_quality.py', '--track', $Track)
if ($Path) {
    $cmdArgs += @('--path', $Path)
}
if ($FailuresOnly) {
    $cmdArgs += '--failures-only'
}
if ($Json) {
    $cmdArgs += '--json'
}

py @cmdArgs
exit $LASTEXITCODE
