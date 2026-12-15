"""Pure language-detection heuristics — no I/O, no network, fully unit-testable.

Scoring (pattern-count) replaced the old first-match scan, which mislabelled
snippets whose substrings happened to match an earlier dictionary entry
(e.g. Go -> python). `baseline_first_match` is kept ONLY as the benchmark
baseline so the improvement stays measured, not anecdotal.
"""
LANGUAGE_MAP: dict[str, list[str]] = {'python': ['def ', 'import ', 'print(', 'class ', 'elif ', 'lambda ', 'async def', 'pip'],
 'javascript': ['const ',
                'let ',
                'var ',
                'function ',
                '=>',
                'console.log',
                'require(',
                'module.exports'],
 'typescript': ['interface ',
                ': string',
                ': number',
                ': boolean',
                'type ',
                'enum ',
                '<T>',
                'as const'],
 'java': ['public class',
          'System.out',
          'void ',
          'String[] args',
          'import java',
          '@Override',
          'extends '],
 'cpp': ['#include', 'std::', 'cout <<', 'int main()', '->', 'nullptr', 'vector<', 'template<'],
 'c': ['#include <stdio', 'printf(', 'malloc(', 'struct ', 'typedef ', 'int main('],
 'rust': ['fn main()',
          'let mut ',
          'impl ',
          'use std::',
          'match ',
          'Result<',
          'Option<',
          'println!'],
 'go': ['package main', 'func ', 'fmt.Print', 'import (', ':=', 'goroutine', 'chan ', 'go func'],
 'ruby': ['def ', 'end\n', 'puts ', 'require ', 'attr_', 'do |', '.each', 'class '],
 'php': ['<?php', 'echo ', '$', '->', 'function ', 'namespace ', 'use \\', 'array('],
 'swift': ['var ', 'let ', 'func ', 'import Swift', 'guard let', 'if let ', '@IBOutlet', 'class '],
 'kotlin': ['fun ', 'val ', 'var ', 'import kotlin', 'data class', 'companion object', '?.'],
 'html': ['<!DOCTYPE', '<html', '<div', '<body', '<head', '<script', '<style', 'href='],
 'css': ['{', 'margin:', 'padding:', 'color:', 'font-size:', 'display:', '@media', 'border:'],
 'sql': ['SELECT ',
         'FROM ',
         'WHERE ',
         'INSERT INTO',
         'CREATE TABLE',
         'UPDATE ',
         'DELETE FROM',
         'JOIN '],
 'bash': ['#!/bin/bash', 'echo ', 'if [', 'for ', 'while ', 'grep ', 'chmod ', 'export '],
 'json': ['{"', '":', '},', '"[', '"]'],
 'yaml': ['---\n', '  - ', ': \n', 'apiVersion:', 'kind:', 'spec:', 'metadata:']}

def detect_language(code: str) -> str:
    code_lower = code.lower()
    scores = {lang: sum(1 for p in pats if p.lower() in code_lower)
              for lang, pats in LANGUAGE_MAP.items()}
    scores = {k: v for k, v in scores.items() if v > 0}
    return max(scores, key=scores.get) if scores else "unknown"


def baseline_first_match(code: str) -> str:
    """Pre-refactor behaviour (dict-order first match). Benchmark baseline only."""
    low = code.lower()
    for lang, patterns in LANGUAGE_MAP.items():
        if any(p.lower() in low for p in patterns):
            return lang
    return "unknown"
