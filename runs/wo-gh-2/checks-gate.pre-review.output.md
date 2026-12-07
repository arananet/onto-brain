# Checks Gate: pre-review
Basis: builder_delta
Attempt: 1

# Check Commands
## Command 1: PYTHONPATH=src:. python3 -m unittest discover -s tests
Exit code: 0
Output:
```
..........................................................................................
----------------------------------------------------------------------
Ran 90 tests in 19.931s

OK

```

## Artifact validation

- builder report: runs/wo-gh-2/builder.output.md
- observed: present
- report source: station
- required literals declared: 2
  - present: S5
  - present: tests
- result: pass
