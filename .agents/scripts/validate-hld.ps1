param(
    [Parameter(Mandatory=$true)]
    [string]$Path,

    [ValidateSet('auto', 'greenfield', 'brownfield')]
    [string]$Mode = 'auto'
)

if (-not (Test-Path $Path)) {
    Write-Error "File not found: $Path"
    exit 1
}

$content = Get-Content -Path $Path -Raw
$errors = @()

# Detect problem type in auto mode
$resolvedMode = $Mode
if ($resolvedMode -eq 'auto') {
    if ($Path -match '06_brownfield_enhancements' -or $content -match '## 1\. Audit & Bottlenecks') {
        $resolvedMode = 'brownfield'
    } else {
        $resolvedMode = 'greenfield'
    }
}

# 1. Zero LaTeX & No Absolute Links check
$latexMatches = [regex]::Matches($content, '\$\$|\\\[|\\\(|\\frac|\\to|\\le|\\times')
if ($latexMatches.Count -gt 0) {
    $errors += "Found $($latexMatches.Count) disallowed LaTeX directive(s)."
}
if ($content -match 'file:///|c:/Repos|C:\\Repos') {
    $errors += "Found absolute local file:// or machine path link; use relative Markdown links instead."
}

# 2. Mode-specific structural checks
if ($resolvedMode -eq 'brownfield') {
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

    foreach ($arch in @('### Current-State Architecture', '### Target-State Architecture', '### Data Integration Strategy')) {
        if ($content -notmatch [regex]::Escape($arch)) {
            $errors += "Missing Brownfield subsection: $arch"
        }
    }

    $blockExplCount = ([regex]::Matches($content, 'Block Explanation')).Count
    if ($blockExplCount -lt 2) {
        $errors += "Expected at least 2 Block Explanation sections (Current-State & Target-State); found $blockExplCount."
    }
} else {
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

    foreach ($ver in @('### Version 1: Simple', '### Version 2: Better', '### Version 3: Enhanced')) {
        if ($content -notmatch [regex]::Escape($ver)) {
            $errors += "Missing HLD stage: $ver"
        }
    }

    $blockExplCount = ([regex]::Matches($content, 'Block Explanation')).Count
    if ($blockExplCount -lt 3) {
        $errors += "Expected at least 3 Block Explanation sections (for V1, V2, V3); found $blockExplCount."
    }

    if ($content -notmatch '### Concrete .*Schema') {
        $errors += "Missing '### Concrete ... Schema' section."
    }
}

# 3. Common Mermaid, Thinking Out Loud & Senior Signals checks
$mermaidCount = ([regex]::Matches($content, '```mermaid')).Count
if ($mermaidCount -lt 3) {
    $errors += "Expected at least 3 Mermaid diagrams; found $mermaidCount."
}

$thinkingCount = ([regex]::Matches($content, 'Thinking Out Loud:')).Count
if ($thinkingCount -lt 4) {
    $errors += "Expected at least 4 'Thinking Out Loud' blocks; found $thinkingCount."
}

if ($content -notmatch 'Senior Signals vs\. Red Flags') {
    $errors += "Missing 'Senior Signals vs. Red Flags' callout."
}

if ($errors.Count -gt 0) {
    Write-Host "FAIL [$resolvedMode]: $Path" -ForegroundColor Red
    foreach ($err in $errors) {
        Write-Host "  - $err" -ForegroundColor Yellow
    }
    exit 1
}

Write-Host "PASS [$resolvedMode]: $Path (Mermaid diagrams: $mermaidCount, Thinking blocks: $thinkingCount)" -ForegroundColor Green
exit 0
