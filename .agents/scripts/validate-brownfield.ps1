param(
    [Parameter(Mandatory=$true)]
    [string]$Path
)

if (-not (Test-Path $Path)) {
    Write-Error "File not found: $Path"
    exit 1
}

$content = Get-Content -Path $Path -Raw
$errors = @()

# 1. Zero LaTeX & No Absolute Links check
$latexMatches = [regex]::Matches($content, '\$\$|\\\[|\\\(|\\frac|\\to|\\le|\\times')
if ($latexMatches.Count -gt 0) {
    $errors += "Found $($latexMatches.Count) disallowed LaTeX directive(s)."
}
if ($content -match 'file:///|c:/Repos|C:\\Repos') {
    $errors += "Found absolute local file:// or machine path link; use relative Markdown links instead."
}

# 2. Required 7 sections for Brownfield
$requiredSections = @(
    '## 1\. Audit & Bottlenecks',
    '## 2\. Keep vs\. Augment vs\. Extract',
    '## 3\. Target Design & Data Integration',
    '## 4\. Zero-Downtime Migration & Rollout Plan',
    '## 5\. Rollback, Blast Radius & Observability',
    '## 6\. Failure Modes & Graceful Degradation',
    '## 7\. Common Follow-Up Curveballs'
)
foreach ($sec in $requiredSections) {
    if ($content -notmatch $sec) {
        $errors += "Missing required Brownfield section: $sec"
    }
}

# 3. Mermaid diagrams (>= 3: Current State, Target State, Migration Flow)
$mermaidCount = ([regex]::Matches($content, '```mermaid')).Count
if ($mermaidCount -lt 3) {
    $errors += "Expected at least 3 Mermaid diagrams (Current State, Target State, Migration Flow); found $mermaidCount."
}

# 4. Block explanations (>= 2: Current State & Target State)
$blockExplCount = ([regex]::Matches($content, 'Block Explanation')).Count
if ($blockExplCount -lt 2) {
    $errors += "Expected at least 2 Block Explanation sections (Current State and Target State); found $blockExplCount."
}

# 5. Thinking Out Loud blocks (>= 4)
$thinkingCount = ([regex]::Matches($content, 'Thinking Out Loud:')).Count
if ($thinkingCount -lt 4) {
    $errors += "Expected at least 4 'Thinking Out Loud' blocks; found $thinkingCount."
}

# 6. Senior Signals vs. Red Flags
if ($content -notmatch 'Senior Signals vs\. Red Flags') {
    $errors += "Missing 'Senior Signals vs. Red Flags' callout."
}

if ($errors.Count -gt 0) {
    Write-Host "FAIL: $Path" -ForegroundColor Red
    foreach ($err in $errors) {
        Write-Host "  - $err" -ForegroundColor Yellow
    }
    exit 1
}

Write-Host "PASS: $Path (Mermaid diagrams: $mermaidCount, Thinking blocks: $thinkingCount)" -ForegroundColor Green
exit 0
