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

# 2. Required 7 sections
$requiredSections = @(
    '## 1\. Requirements',
    '## 2\. Core Entities',
    '## 3\. API / System Interface',
    '## 4\. High-Level Design & Data Flow',
    '## 5\. Deep Dives',
    '## 6\. Failure Modes & Graceful Degradation',
    '## 7\. Common Follow-Up Curveballs'
)
foreach ($sec in $requiredSections) {
    if ($content -notmatch $sec) {
        $errors += "Missing required section: $sec"
    }
}

# 3. 3-Stage HLD Evolution (V1, V2, V3)
foreach ($ver in @('### Version 1: Simple', '### Version 2: Better', '### Version 3: Enhanced')) {
    if ($content -notmatch [regex]::Escape($ver)) {
        $errors += "Missing HLD stage: $ver"
    }
}

# 4. Mermaid diagrams (>= 3)
$mermaidCount = ([regex]::Matches($content, '```mermaid')).Count
if ($mermaidCount -lt 3) {
    $errors += "Expected at least 3 Mermaid diagrams (V1, V2, V3); found $mermaidCount."
}

# 5. Block explanations (>= 3)
$blockExplCount = ([regex]::Matches($content, 'Block Explanation')).Count
if ($blockExplCount -lt 3) {
    $errors += "Expected at least 3 Block Explanation sections (for V1, V2, V3); found $blockExplCount."
}

# 6. Thinking Out Loud blocks (>= 4)
$thinkingCount = ([regex]::Matches($content, 'Thinking Out Loud:')).Count
if ($thinkingCount -lt 4) {
    $errors += "Expected at least 4 'Thinking Out Loud' blocks; found $thinkingCount."
}

# 7. Concrete Schema & Senior Signals
if ($content -notmatch '### Concrete .*Schema') {
    $errors += "Missing '### Concrete ... Schema' section."
}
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
