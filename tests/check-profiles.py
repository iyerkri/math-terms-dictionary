#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Check both profiles against the bundled keyboard test with local Hunspell."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
import build


def check(condition, reason):
    if not condition:
        raise SystemExit(reason)


def main(tmp):
    paths = [ROOT, ROOT / "permissive"]
    check((paths[0] / "en_MATH.dic").read_bytes() == (paths[1] / "en_MATH.dic").read_bytes(),
          "The two vocabulary files must be identical.")
    standard, permissive = [(d / "en_MATH.aff").read_text(encoding="utf-8") for d in paths]
    check(standard.count("FORBIDWARN\n") == 1 and
          standard.replace("FORBIDWARN\n", "") == permissive, "Unexpected affix differences.")
    words = set((ROOT / "words.txt").read_text(encoding="utf-8").splitlines())
    alerts = {r["technical_word"] for r in build.read("warnings.tsv")}
    trials = list(build.read("evidence/keyboard-pairs.tsv"))
    actual = {r["technical_word"] for r in trials
              if int(r["ordinary_papers"]) >= build.MIN_RATIO * int(r["technical_papers"])}
    check(alerts == actual, "Warning words differ from the threshold rule.")
    for r in trials:
        op = build.keyboard_edits(r["ordinary_word"]).get(r["technical_word"])
        check(op == r["edit"], "Mismatched keyboard edit")
    def flagged(seq, dicts):
        proc = subprocess.run(["hunspell", "-i", "UTF-8", "-d", dicts, "-l"], cwd=tmp,
                              input="\n".join(sorted(seq)) + "\n", text=True,
                              encoding="utf-8", check=True, capture_output=True,
                              env=dict(os.environ, HOME=tmp, DICPATH=tmp))
        check(not proc.stderr, proc.stderr)
        return set(proc.stdout.splitlines())
    check(not flagged({r["ordinary_word"] for r in trials}, "en_US"),
          "An ordinary source word is absent from this en_US installation.")
    for path, blocked in zip(paths, [alerts, set()]):
        profile = "Standard" if path == ROOT else "Permissive"
        prefix = str(path / "en_MATH")
        actual = flagged(words, prefix)
        check(actual == blocked, f"{profile} unexpected results: {sorted(actual ^ blocked)[:20]}")
        print(f"{profile} · {len(words) - len(actual):,} accepted and {len(actual)} flagged.")
        for caps in (False, True):
            targets = [r["technical_word"] for r in trials]
            if caps:
                targets = [t.capitalize() for t in targets]
            expected = {t for t in targets if t.lower() in blocked}
            result = flagged(set(targets), "en_US," + prefix)
            masked = expected & (set(targets) - flagged(set(targets), "en_US"))
            if masked:
                print("US English independently accepts:", ", ".join(sorted(masked)))
            check(result == expected - masked, "Unexpected result with en_US for " + profile)
            print("  %s collision pairs flagged: %d of %d" %
                  ("Title-case" if caps else "Lowercase", sum(t in result for t in targets), len(targets)))
    print("Both profiles passed.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        main(tmp)
