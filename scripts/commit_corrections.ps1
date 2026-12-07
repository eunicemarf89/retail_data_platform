# Commit all the corrections in small, meaningful commits, then push. Run from the project root:
#   .\scripts\commit_corrections.ps1
if (-not (Test-Path ".git")) {
    Write-Host "Run this from the project root (the folder that contains .git)" -ForegroundColor Red
    exit 1
}

git rm --cached --ignore-unmatch -q .env 2>$null          # safety: the secrets file must never be tracked

function Commit-Group {
    param([string]$Message, [string[]]$Paths, [string[]]$Removals = @())
    foreach ($p in $Paths) { if (Test-Path $p) { git add -- $p } }
    foreach ($f in $Removals) {
        if (Test-Path $f) { Remove-Item $f -Force }
        git rm -q --cached --ignore-unmatch $f 2>$null
    }
    git diff --cached --quiet
    if ($LASTEXITCODE -ne 0) {
        git commit -q -m $Message
        Write-Host "committed: $Message" -ForegroundColor Green
    } else {
        Write-Host "nothing new for: $Message"
    }
}

Commit-Group "fix(extract): read the source in short keyset pages with retries" @("src/extract.py", "src/sqlbuilders.py")
Commit-Group "fix(load): pass retry settings and use a smaller default page size" @("src/load.py", "src/main.py", "src/config.py", ".env.example")
Commit-Group "fix(dbt): let the incremental fact table fill when it exists but is empty" @("dbt_project/models/marts/fact_order_items.sql")
Commit-Group "test(dbt): fail when a fact table is empty" @("dbt_project/tests/assert_fact_not_empty.sql")
Commit-Group "feat(dq): add data quality checks, incident log and report generator" @("src/dq_checks.py", "src/dq_report.py", "src/incidents.py", "scripts/generate_dq_report.py")
Commit-Group "test: add unit tests for keyset paging and the report engine" @("tests")
Commit-Group "chore: add python-docx, update ignore rules and helper scripts" @("requirements.txt", ".gitignore", "scripts", "dbt_project/profiles.yml.simple", "dbt_project/profiles.yml.example")
Commit-Group "docs: add the Master Guide, README, cover page and ERD" @("docs/Master_Guide.pdf", "docs/COVER_PAGE.md", "docs/warehouse_erd.md", "README.md") @("docs/CODE_COMPANION.md", "docs/Code_Companion.pdf", "docs/DEMO_SCRIPT.md", "docs/LEARNING_GUIDE.md", "docs/Learning_Guide.pdf", "docs/MASTER_GUIDE.md", "docs/SETUP_GUIDE.md", "docs/Setup_Guide.pdf")
Commit-Group "docs: add the data quality report (Markdown and Word)" @("docs/data_quality_report.md", "docs/data_quality_report.docx")
Commit-Group "chore: add remaining project files (src, SQL, dbt)" @("src", "sql", "dbt_project", "logs/.gitkeep")

Write-Host ""
Write-Host "Files still not committed (should be empty, or only local files such as .env):"
git status --short
Write-Host ""
Write-Host "Commits so far: $(git rev-list --count HEAD)"
git push
if ($LASTEXITCODE -ne 0) {
    Write-Host "Push failed. Try: git pull --rebase   then   git push   (or check your internet and git remote -v)" -ForegroundColor Yellow
}
