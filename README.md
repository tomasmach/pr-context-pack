# PR Context Pack

A practical generator for pull request context.
It creates a clean markdown report so PR drafting and review are faster and more consistent.

## Features

The generated report includes:
- current branch, HEAD, and comparison target
- commit list for the PR range
- diff summary and top changed files
- full changed file list
- risk scan for markers (`TODO`, `FIXME`, `HACK`, `XXX`)
- ready to use PR checklist and description template

## Usage

```bash
python3 prcontextpack.py \
  --repo /path/to/repository \
  --out PR_CONTEXT_PACK.md \
  --base origin/main
```

Example:

```bash
python3 prcontextpack.py \
  --repo . \
  --out PR_CONTEXT_PACK.md \
  --base origin/main
```

## Notes

- If the selected base reference is missing, the tool falls back to `HEAD~10`.
- Output is plain markdown, ready to paste into a PR description.
