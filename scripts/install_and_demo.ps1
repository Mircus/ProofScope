# Run from the extracted ProofScope project directory.
$ErrorActionPreference = 'Stop'
if (-not (Test-Path '.\pyproject.toml')) { throw 'Run this script from ProofScope root.' }
py -3 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw 'Failed to create Python venv' }
& '.\.venv\Scripts\python.exe' -m pip install -e .
if ($LASTEXITCODE -ne 0) { throw 'Python package installation failed' }
& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Unit tests failed' }
& '.\.venv\Scripts\proofscope.exe' demo -o out\chevalley
if ($LASTEXITCODE -ne 0) { throw 'ProofScope demo failed' }
Start-Process (Resolve-Path 'out\chevalley\proofscope.html')
