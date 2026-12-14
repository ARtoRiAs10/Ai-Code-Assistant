"""Bench: language detection accuracy — first-match baseline vs scoring production."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from services.openrouter import LANGUAGE_MAP, detect_language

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

def baseline_first_match(code):
    low = code.lower()
    for lang, patterns in LANGUAGE_MAP.items():
        if any(p.lower() in low for p in patterns):
            return lang
    return "unknown"

def main():
    b = sum(baseline_first_match(c) == exp for exp, c in CASES)
    p = sum(detect_language(c) == exp for exp, c in CASES)
    for exp, c in CASES:
        print(f"{exp}: baseline={baseline_first_match(c)} production={detect_language(c)}")
    print(f"baseline accuracy {b}/{len(CASES)} = {b/len(CASES):.1%} | production {p}/{len(CASES)} = {p/len(CASES):.1%}")

if __name__ == "__main__":
    main()
