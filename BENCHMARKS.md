# Benchmarks — Ai-Code-Assistant

Reproduce: `cd backend && python benchmarks/bench.py` (no network, no API key needed).

## What was tested and what improved (measured 2026-12-15, this machine)

| # | What was done | Before | After | Improvement |
|---|---|---|---|---|
| 1 | Language detection accuracy, first-match scan vs scored pattern-counting, on an 8-snippet labelled golden set (python/js/go/rust/java/sql/php/bash) | 4/8 = **50%** | 8/8 = **100%** | **+50 pp accuracy** |
| 2 | Detector latency (same corpus ×2000, `timeit`) | 0.002 s (0.001 ms/op) | 0.073 s (0.037 ms/op) | +0.036 ms/op cost — trading a negligible amount of CPU for +50 pp accuracy; detection is not the bottleneck (LLM calls take seconds) |
| 3 | Backend test suite | 0 tests | **23 passing** (8 unit + 9 integration + 3 BDD scenarios + 3 LLM-client) | new |
| 4 | Backend line coverage (`pytest --cov=app`) | n/a (no tests) | **90%** (306 stmts) | new |
| 5 | Frontend typecheck | untested after restructure | `npx tsc --noEmit` clean | verified post-restructure |

Baseline failure mode (why first-match scored low): dictionary order wins over
actual content — go→python (`def`/`print` substrings), rust→javascript,
java→python, bash→php. The scored detector counts pattern hits per language
and picks the maximum, which fixes all four.

Honesty note: the +50 pp gain comes from the scoring heuristic introduced in
the previous production pass; this pass **kept it as `baseline_first_match`
next to production `detect_language`** so the improvement stays continuously
measured by `tests/unit/test_language.py::test_baseline_is_worse_than_production`
and this bench script, instead of relying on a README claim.

Live LLM latency/quality is **not** benchmarked here: it depends on the
OpenRouter free-model queue and needs a real key. No numbers are invented.
