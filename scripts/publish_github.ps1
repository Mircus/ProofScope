# Creates a new PUBLIC GitHub repository using authenticated GitHub CLI.
# Does not overwrite or force-push an existing repository.
param([string]$Owner='Mircus', [string]$Repo='ProofScope')
$ErrorActionPreference = 'Stop'
if (-not (Test-Path '.\pyproject.toml')) { throw 'Run from ProofScope root.' }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'Install Git first.' }
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'Install GitHub CLI first: https://cli.github.com/' }
gh auth status
if ($LASTEXITCODE -ne 0) { throw 'Run gh auth login first.' }
if (-not (Test-Path '.\.git')) {
    git init
    if ($LASTEXITCODE -ne 0) { throw 'git init failed.' }
}
git add .
if ($LASTEXITCODE -ne 0) { throw 'git add failed.' }
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) { git commit -m 'Initial ProofScope v0.1 research prototype' }
if ($LASTEXITCODE -ne 0) { throw 'git commit failed: configure git user.name and user.email.' }
git branch -M main
if ($LASTEXITCODE -ne 0) { throw 'Branch switch failed.' }
gh repo create "$Owner/$Repo" --public --source . --remote origin --push
if ($LASTEXITCODE -ne 0) { throw 'Could not create or push. If a remote repo already exists, inspect git remote -v; no force-push attempted.' }
Write-Host "Published: https://github.com/$Owner/$Repo"
