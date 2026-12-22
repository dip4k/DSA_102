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

# 2. Depth check (must be substantial, interview-ready deep dive)
$wordCount = ($content -split '\s+').Count
if ($wordCount -lt 1500) {
    $errors += "Content too shallow ($wordCount words). Expected >= 1500 words for deep-dive interview readiness."
}

# 3. Mermaid diagrams (>= 3)
$mermaidCount = ([regex]::Matches($content, '```mermaid')).Count
if ($mermaidCount -lt 3) {
    $errors += "Expected at least 3 Mermaid diagrams; found $mermaidCount."
}

# 4. Structured comparison tables (>= 3)
$tableCount = ([regex]::Matches($content, '\| :---')).Count
if ($tableCount -lt 3) {
    $errors += "Expected at least 3 Markdown comparison tables; found $tableCount."
}

# 5. Interview-ready signals / scripts
if ($content -notmatch '(Interview|Say This|Senior Signal|When to Pick)') {
    $errors += "Missing explicit interview phrasing / Senior Signal guidance."
}

if ($errors.Count -gt 0) {
    Write-Host "FAIL: $Path" -ForegroundColor Red
    foreach ($err in $errors) {
        Write-Host "  - $err" -ForegroundColor Yellow
    }
    exit 1
}

Write-Host "PASS: $Path (Words: $wordCount, Mermaid: $mermaidCount, Tables: $tableCount)" -ForegroundColor Green
exit 0
