# Checks Gate: pre-review
Basis: builder_delta
Attempt: 1

# Protected Path Additions (Observed, Not Violations)
Protected path addition (observed): tests/__pycache__/test_extraction_user_agent.cpython-312.pyc (matches tests/)
Protected path addition (observed): tests/test_extraction_user_agent.py (matches tests/)

# Check Commands
## Command 1: PYTHONPATH=src:. python3 -m unittest discover -s tests
Exit code: 0
Output:
```
..........................................................................................
----------------------------------------------------------------------
Ran 90 tests in 19.304s

OK

```

## Artifact validation

- builder report: runs/wo-gh-1/builder.output.md
- observed: present
- report source: station
- required literals declared: 7
  - present: S1
  - present: S2
  - present: S3
  - present: S4
  - present: S5
  - present: S6
  - present: tests
- result: pass
