# Benchmarks (`python benchmarks/bench.py` in ai-code-assistant/backend/)
Language detection on 8 labelled snippets (python/js/go/rust/java/sql/php/bash).
Baseline = first-match dictionary scan (dict order). Production = scored pattern counts.
| Metric | Baseline | Production | Delta |
|---|---|---|---|
| Detection accuracy | 4/8 = 50% | **8/8 = 100%** | **+50 pp** |
| Tests (backend) | 0 | **7 passing** (health, heuristic, analyze+history flow w/ mocked LLM, caps, delete-guard) | new |
| Frontend typecheck/build | untested | `tsc --noEmit` clean, `next build` passes | new |
Note: first-match mislabels go→python (`def`/`print` substrings win by dict order), rust→javascript, java→python, bash→php.
