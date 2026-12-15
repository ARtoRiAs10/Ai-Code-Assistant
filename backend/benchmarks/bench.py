"""Benchmarks — run: python benchmarks/bench.py

1. Accuracy: first-match baseline vs scored production detection (8-label golden set).
2. Latency: production detector throughput (does not call any LLM/network).
Methodology + interpretation: ../../BENCHMARKS.md
"""
import sys
import timeit
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.domain.language import baseline_first_match, detect_language

CASES = [
    ("python", "def foo(x):\n    print(len(str(x)))\n    return x"),
    ("javascript", "const f = (a) => { console.log(a) }; module.exports = f;"),
    ("go", "package main\nimport \"fmt\"\nfunc main() { fmt.Print(\"hi\") }"),
    ("rust", "fn main() { let x: Option<i32> = None; println!(\"{:?}\", x); }"),
    ("java", "public class Main { public static void main(String[] args) { System.out.println(1); } }"),
    ("sql", "SELECT name FROM users WHERE id = 1 JOIN orders ON 1=1;"),
    ("php", "<?php echo $x; ?>"),
    ("bash", "#!/bin/bash\necho hello | grep h\nfor i in 1; do echo $i; done"),
]

def main():
    b = sum(baseline_first_match(c) == e for e, c in CASES)
    p = sum(detect_language(c) == e for e, c in CASES)
    for e, c in CASES:
        print(f"{e}: baseline={baseline_first_match(c)} production={detect_language(c)}")
    print(f"baseline accuracy {b}/{len(CASES)} = {b/len(CASES):.1%} | production {p}/{len(CASES)} = {p/len(CASES):.1%}")
    corpus = "\n".join(c for _, c in CASES)
    n = 2000
    t_prod = timeit.timeit(lambda: detect_language(corpus), number=n)
    t_base = timeit.timeit(lambda: baseline_first_match(corpus), number=n)
    print(f"latency x{n}: baseline={t_base:.3f}s ({t_base/n*1e3:.3f} ms/op) | production={t_prod:.3f}s ({t_prod/n*1e3:.3f} ms/op)")

if __name__ == "__main__":
    main()
