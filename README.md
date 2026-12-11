# benchcheck-action

A GitHub Action that flags benchmark scripts missing honesty basics, in the PR where they are introduced.

Born from a real failure: a benchmark that claimed a speedup while timing Python launch overhead, not the GPU — no warmup, no sync, no correctness check. The number was precise, reproducible, and wrong.

## What it checks

| Rule | Severity | Meaning |
|---|---|---|
| `warmup` | error | No warmup before timing |
| `cuda-sync` | error | GPU timing without `synchronize()` / CUDA events |
| `correctness` | error | No `allclose` / `assert` against a reference |
| `aa-control` | warning | No A/A control (same code timed twice) |
| `variance` | warning | Single run, no median/stdev/percentiles |
| `size` | warning | Speedup claimed without problem size |

Findings appear as GitHub annotations on the PR and a summary table in the job summary.

## Usage

```yaml
name: benchcheck
on: [pull_request]
jobs:
  benchcheck:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: gaidar0yegor/benchcheck-action@v1
        with:
          path: benchmarks/   # file or directory, default "."
          fail-on: error      # error | warning | never, default "error"
```

Locally, no dependencies (stdlib only, Python ≥ 3.10):

```bash
python -m benchcheck benchmarks/ --fail-on warning
```

## Honest scope

These are **heuristics** (AST + regex over source), not proof:

- Passing means the basics are *mentioned*, not that they are correct. A warmup loop that warms the wrong thing passes.
- Failing can be a false positive: helpers in another file, custom timing harnesses, and non-Python benchmarks are invisible to it.
- It does not run your benchmark, measure anything, or verify numbers.

It catches the common, embarrassing cases cheaply in CI. That is the whole claim.

## Tests

```bash
python -m unittest discover -s tests -v
```

Fixtures: a good bench (passes), a bad bench (flagged on 5+ rules), a non-benchmark module (ignored).

MIT © Yegor Gaidar
