#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Compare spelling warnings on the Standard list and optionally on unseen papers."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TYPOS = ["monotonicitty", "submodularitty", "autoencodder"]


def hunspell(directory, words, dictionaries):
    proc = subprocess.run(
        ["hunspell", "-i", "UTF-8", "-d", dictionaries, "-l"],
        cwd=directory, env=dict(os.environ, HOME=str(directory), DICPATH=str(directory)),
        input="\n".join(words) + "\n", encoding="utf-8", capture_output=True, check=True,
    )
    flagged = set(proc.stdout.splitlines())
    if proc.stderr or flagged.difference(words):
        raise RuntimeError(proc.stderr or "Hunspell split a token unexpectedly")
    return flagged


def cspell(directory, words, executable, imports):
    config = {
        "version": "0.2", "language": "en-US", "import": imports,
        "maxNumberOfProblems": len(words) * 4, "maxDuplicateProblems": len(words) * 4,
    }
    (directory / "cspell.json").write_text(json.dumps(config), encoding="utf-8")
    (directory / "sample.txt").write_text("\n".join(words) + "\n", encoding="utf-8")
    proc = subprocess.run(
        [executable, "--no-progress", "--no-summary", "--no-color", "sample.txt"],
        cwd=directory, env=dict(os.environ, HOME=str(directory)),
        encoding="utf-8", capture_output=True,
    )
    if proc.returncode != 1 or proc.stderr:
        raise RuntimeError(proc.stderr or "Expected CSpell to flag the controls")
    # A single word may trigger multiple diagnostics or only a substring warning.
    flagged = set()
    for line in proc.stdout.splitlines():
        match = re.search(r"sample\.txt:(\d+):", line)
        if not match:
            raise RuntimeError(f"Unexpected CSpell diagnostic: {line}")
        flagged.add(words[int(match[1]) - 1])
    return flagged


def measure(papers, args):
    counts = Counter(word for paper in papers.values() for word in paper)
    words = list(counts) + TYPOS
    if len(set(words)) != len(words):
        raise RuntimeError("A control spelling appears in the input")
    print(f"{len(counts):,} distinct spellings, {sum(counts.values()):,} occurrences")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        if args.hunspell:
            baseline = hunspell(folder, words, "en_US")
            report("Hunspell en_US", baseline, counts)
            standard = hunspell(folder, words, f"en_US,{ROOT / 'en_MATH'}")
            report("  + Standard", standard, counts, baseline, papers)
        if args.cspell:
            executable = args.cspell / ".bin" / "cspell"
            science = str(args.cspell / "@cspell/dict-scientific-terms-us/cspell-ext.json")
            profile = str(ROOT / "cspell/standard.json")
            report("CSpell en-US", cspell(folder, words, executable, []), counts)
            baseline = cspell(folder, words, executable, [science])
            report("  + scientific", baseline, counts)
            standard = cspell(folder, words, executable, [science, profile])
            report("  + scientific + Standard", standard, counts, baseline, papers)


def report(label, flags, counts, baseline=None, papers=None):
    if not flags.issuperset(TYPOS):
        raise RuntimeError(f"{label} missed at least one typo control")
    flags = flags.difference(TYPOS)
    total = sum(counts[w] for w in flags)
    print(f"{label}: {total:,} flags ({len(flags):,} distinct), all typo controls caught")
    if baseline is None:
        return
    old = baseline.difference(TYPOS)
    previous = sum(counts[w] for w in old)
    if len(papers) == 1:
        return
    fewer = sum(sum(w in flags for w in p) < sum(w in old for w in p) for p in papers.values())
    added = sum(counts[w] for w in flags - old)
    if previous:
        print(f"    Net reduction {(previous-total)/previous:.1%}, {previous-total:,} fewer flags, "
              f"{added:,} new flags, {fewer:,}/{len(papers):,} papers with fewer flags")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hunspell", action="store_true", help="Use local Hunspell and en_US")
    parser.add_argument("--cspell", type=Path, help="node_modules with CSpell and the scientific package")
    parser.add_argument("--papers", action="store_true", help="Also fetch and test arXiv metadata")
    args = parser.parse_args()
    if not (args.hunspell or args.cspell):
        parser.error("Select --hunspell, --cspell PATH or both")
    if args.cspell:
        args.cspell = args.cspell.resolve()
    print("Standard word list")
    measure({"list": (ROOT / "words-standard.txt").read_text(encoding="utf-8").splitlines()}, args)
    if args.papers:
        from arxiv_sample import sample
        print("\nOctober 2026 titles and abstracts")
        measure(sample(), args)


if __name__ == "__main__":
    main()
