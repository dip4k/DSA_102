param(
    [ValidateSet('all', 'dsa', 'lld', 'hld')]
    [string]$Track = 'all',

    [string]$Path = '',

    [int]$Limit = 0,

    [switch]$Json,

    [switch]$IncludeFiles
)

$cmdArgs = @('.agents/scripts/analyze_course_react.py', '--track', $Track)
if ($Path) {
    $cmdArgs += @('--path', $Path)
}
if ($Limit -gt 0) {
    $cmdArgs += @('--limit', "$Limit")
}
if ($Json) {
    $cmdArgs += '--json'
}
if ($IncludeFiles) {
    $cmdArgs += '--include-files'
}

py @cmdArgs
exit $LASTEXITCODE
