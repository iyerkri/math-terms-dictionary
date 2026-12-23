#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Check LTeX+ dictionary contents and the actual en-US LaTeX diagnostics offline."""
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def lines(path):
    return (ROOT / path).read_text(encoding="utf-8").splitlines()


def table(path):
    return list(csv.DictReader(lines(path), delimiter="\t"))


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def check_lists():
    standard = lines("ltex/standard.txt")
    contextual = lines("ltex/contextual.txt")
    words = set(lines("words-standard.txt"))
    names = {row["word"] for row in table("terms.tsv") if row["rule"] == "P"}
    exceptions = {row["phrase"] for row in table("evidence/ltex-phrases.tsv")}
    check(len(set(standard)) == len(standard) and set(standard) == words | exceptions,
          "Unexpected LTeX+ Standard contents")
    check(len(set(contextual)) == len(contextual) and
          {w for w in contextual if " " not in w} == words - names and
          exceptions <= set(contextual), "Unexpected LTeX+ Contextual contents")
    examples = {row["example"] for row in table("terms.tsv") if row["rule"] == "P"}
    check(examples <= set(contextual), "Missing technical expression")
    print(f"Checked {len(standard):,} Standard and {len(contextual):,} Contextual entries.")
    return {"standard": standard, "contextual": contextual,
            "permissive": lines("words.txt")}, sorted(exceptions)


def main():
    profiles, phrases = check_lists()
    cli = shutil.which("ltex-cli-plus")
    check(cli, "This optional integration test needs ltex-cli-plus 19 or later on PATH.")
    cli = str(Path(cli).absolute())
    # Each tuple pairs a sentence with the profiles that should report a spelling error.
    all_profiles = set(profiles)
    restricted = {"standard", "contextual"}
    tests = [
        ("The number of servers is four.", set()),
        ("The nimber of servers is four.", restricted),
        ("The nimbers of users differ.", restricted),
        ("We study nimber theory.", restricted),
        ("Nimber addition is associative.", set()),
        ("We study nimber~multiplication.", set()),
        ("The model exhibits submodularity.", set()),
        ("The model exhibits submodularitty.", all_profiles),
        ("We assume monotonicitty.", all_profiles),
        ("We study the Vickrey auction.", set()),
        ("We study the Vickrey model.", {"contextual"}),
        ("We apply the Amdahl law.", set()),
        ("We apply the Amdahl model.", {"contextual"}),
    ]
    mixed = "We study nimber addition and the nimber of servers."
    with tempfile.TemporaryDirectory() as tmp:
        for profile, entries in profiles.items():
            cases = tests.copy()
            if profile != "permissive":
                cases.extend(("We consider " + phrase + ".", set()) for phrase in phrases)
                cases.append((mixed, restricted))
            if profile == "contextual":
                cases.append(("We use the Gibbard-Satterthwaite theorem.", set()))
            source = [r"\documentclass{article}", r"\begin{document}"]
            expected = set()
            for sentence, flagged in cases:
                if profile in flagged:
                    expected.add(len(source) + 1)
                source.extend((sentence, ""))
            source.append(r"\end{document}")
            (Path(tmp) / "sample.tex").write_text("\n".join(source) + "\n", encoding="utf-8")
            # Like the VS Code client, expand the file into an array before sending it.
            config = {"ltex": {"language": "en-US", "dictionary": {"en-US": entries}}}
            (Path(tmp) / "test.json").write_text(json.dumps(config), encoding="utf-8")
            run = subprocess.run([cli, "--client-configuration=test.json", "sample.tex"],
                                 cwd=tmp, capture_output=True, text=True,
                                 encoding="utf-8", timeout=120)
            hits = re.findall(r"^.*?sample\.tex:(\d+):(\d+):.*\[MORFOLOGIK_RULE_EN_US\]",
                              run.stdout, re.MULTILINE)
            actual = {int(line) for line, col in hits}
            delta = [source[n - 1] for n in sorted(expected ^ actual)]
            check(run.returncode == 3 and actual == expected and len(hits) == len(expected),
                  f"{profile} failed (exit {run.returncode}). Check {delta}.\n"
                  + run.stderr[:500] + "\n" + run.stdout[:900])
            if profile != "permissive":
                check((str(source.index(mixed) + 1), str(mixed.rindex("nimber") + 1)) in hits,
                      "Incorrect position for the unqualified nimber")
            print(f"LTeX+ {profile} passed {len(cases)} LaTeX cases.")


if __name__ == "__main__":
    main()
