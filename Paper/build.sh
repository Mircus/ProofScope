#!/usr/bin/env bash
# Reproducible build of Paper/main.pdf from the committed Paper/main.tex and Paper/refs.bib.
#
# Uses the Docker image texlive/texlive:latest-medium: pdflatex, bibtex, then
# three more pdflatex passes, with SOURCE_DATE_EPOCH = commit time of the last
# commit touching Paper/main.tex or Paper/refs.bib, and FORCE_SOURCE_DATE=1.
# Fails on any LaTeX error, warning, undefined reference, overfull or underfull
# box, and on any BibTeX warning. Output is written to Paper/main.pdf.
#
# Check: run it on a clean checkout, then `git diff --exit-code Paper/main.pdf`.
# The result is byte-identical only for the same TeX Live image version.
# Use --worktree to build the uncommitted working-tree sources instead (drafts).
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
if [ "${1:-}" = "--worktree" ]; then
  cp Paper/main.tex Paper/refs.bib "$work/"
  epoch=$(date +%s)
else
  git show HEAD:Paper/main.tex > "$work/main.tex"
  git show HEAD:Paper/refs.bib > "$work/refs.bib"
  epoch=$(git log -1 --format=%ct -- Paper/main.tex Paper/refs.bib)
fi
mount="$work"
command -v cygpath >/dev/null && mount=$(cygpath -w "$work")
MSYS_NO_PATHCONV=1 docker run --rm -e SOURCE_DATE_EPOCH="$epoch" -e FORCE_SOURCE_DATE=1 \
  -v "$mount:/work" -w /work texlive/texlive:latest-medium \
  sh -c 'pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null || { tail -40 main.log; exit 1; }
         bibtex main >/dev/null || { cat main.blg; exit 1; }
         if grep -q "^Warning--" main.blg; then grep "^Warning--" main.blg; exit 1; fi
         for i in 1 2 3; do pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null || { tail -40 main.log; exit 1; }; done
         if grep -qE "^!|Overfull|Underfull|undefined|LaTeX Warning|Package .* Warning" main.log; then
           grep -E "^!|Overfull|Underfull|undefined|LaTeX Warning|Package .* Warning" main.log; exit 1; fi
         grep -o "Output written on main.pdf ([0-9]* pages" main.log'
cp "$work/main.pdf" Paper/main.pdf
echo "Built Paper/main.pdf (SOURCE_DATE_EPOCH=$epoch)"
