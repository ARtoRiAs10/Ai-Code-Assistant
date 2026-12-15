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

def test_scored_detection_labels_all_cases():
    for expected, code in CASES:
        assert detect_language(code) == expected, expected

def test_unknown_for_plain_text():
    assert detect_language("hello world plain text") == "unknown"
    assert detect_language("") == "unknown"

def test_baseline_is_worse_than_production():
    # Pins the measured improvement: first-match < scoring on the golden set.
    base = sum(baseline_first_match(c) == e for e, c in CASES)
    prod = sum(detect_language(c) == e for e, c in CASES)
    assert prod > base
