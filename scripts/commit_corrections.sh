#!/usr/bin/env bash
# Commit all the corrections in small, meaningful commits, then push. Run from the project root.
#   bash scripts/commit_corrections.sh
set -u
[ -d .git ] || { echo "Run this from the project root (the folder that contains .git)"; exit 1; }

git rm --cached --ignore-unmatch -q .env 2>/dev/null      # safety: the secrets file must never be tracked

# commit_group "message" "path1 path2 ..." ["old1 old2 ..."]   (third argument: files to delete)
commit_group() {
  msg="$1"; paths="$2"; removals="${3:-}"
  for p in $paths; do [ -e "$p" ] && git add -- "$p"; done
  for f in $removals; do rm -f "$f"; git rm -q --cached --ignore-unmatch "$f" 2>/dev/null; done
  if git diff --cached --quiet; then echo "nothing new for: $msg"
  else git commit -q -m "$msg" && echo "committed: $msg"; fi
}

commit_group "fix(extract): read the source in short keyset pages with retries" "src/extract.py src/sqlbuilders.py"
commit_group "fix(load): pass retry settings and use a smaller default page size" "src/load.py src/main.py src/config.py .env.example"
commit_group "fix(dbt): let the incremental fact table fill when it exists but is empty" "dbt_project/models/marts/fact_order_items.sql"
commit_group "test(dbt): fail when a fact table is empty" "dbt_project/tests/assert_fact_not_empty.sql"
commit_group "feat(dq): add data quality checks, incident log and report generator" "src/dq_checks.py src/dq_report.py src/incidents.py scripts/generate_dq_report.py"
commit_group "test: add unit tests for keyset paging and the report engine" "tests"
commit_group "chore: add python-docx, update ignore rules and helper scripts" "requirements.txt .gitignore scripts dbt_project/profiles.yml.simple dbt_project/profiles.yml.example"
commit_group "docs: add the Master Guide, README, cover page and ERD" "docs/Master_Guide.pdf docs/COVER_PAGE.md docs/warehouse_erd.md README.md" \
  "docs/CODE_COMPANION.md docs/Code_Companion.pdf docs/DEMO_SCRIPT.md docs/LEARNING_GUIDE.md docs/Learning_Guide.pdf docs/MASTER_GUIDE.md docs/SETUP_GUIDE.md docs/Setup_Guide.pdf"
commit_group "docs: add the data quality report (Markdown and Word)" "docs/data_quality_report.md docs/data_quality_report.docx"
commit_group "chore: add remaining project files (src, SQL, dbt)" "src sql dbt_project logs/.gitkeep"

echo; echo "Files still not committed (should be empty or only local files such as .env):"
git status --short
echo; echo "Commits so far: $(git rev-list --count HEAD)"
if git push; then echo "Pushed to GitHub."; else echo "Push failed. Try: git pull --rebase   then   git push   (or check your internet and git remote -v)"; fi
