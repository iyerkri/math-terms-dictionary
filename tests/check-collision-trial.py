#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Test an experimental Hunspell flag set without changing any release files."""
import csv
from pathlib import Path
import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def main():
    with (ROOT / "tests/collision-trial.tsv").open(encoding="utf-8") as f:
        cases = list(csv.DictReader(f, delimiter="\t"))
    targets = {r["technical_word"] for r in cases}
    ordinary = {r["ordinary_word"] for r in cases}
    assert len(targets) == 5 and len(cases) == 6 and not targets & ordinary
    removed = {"digram", "Digram"}
    ordinary.add("diagram")
    words = sorted(ordinary | targets | {w.capitalize() for w in ordinary | targets} | removed)
    dictionary = (ROOT / "en_MATH.dic").read_text(encoding="utf-8").splitlines()
    assert targets <= set(dictionary[1:]), "Trial words must be unflagged in current Standard"
    assert "digram" not in {w.split("/")[0] for w in dictionary[1:]}, "Removed word returned"
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        env = dict(os.environ, HOME=tmp, XDG_CONFIG_HOME=tmp)
        (p / "trial.aff").write_bytes((ROOT / "en_MATH.aff").read_bytes())
        (p / "trial.dic").write_text("\n".join(
            [dictionary[0]] + [w + "/W" if w in targets else w for w in dictionary[1:]]
        ) + "\n", encoding="utf-8")
        def flags(supplement):
            r = subprocess.run(["hunspell", "-i", "UTF-8", "-d", supplement, "-l"],
                               input="\n".join(words) + "\n", text=True, capture_output=True,
                               cwd=p, env=env, check=True)
            if r.stderr:
                raise RuntimeError(r.stderr)
            return set(r.stdout.splitlines())
        expected = targets | {w.capitalize() for w in targets}
        baseline = flags("en_US")
        assert baseline == (expected - {"Nome"}) | removed, "Unexpected baseline; verify the English dictionary version"
        print("The English baseline already accepts capitalized Nome (proper name).")
        assert flags(f"en_US,{ROOT / 'en_MATH'}") == removed
        assert flags(f"en_US,{p / 'trial'}") == baseline
        assert flags(f"en_US,{ROOT / 'permissive/en_MATH'}") == removed
    print(f"Trial: {len(targets)} distinct words, {len(cases)} pairs. All lowercase controls and detectable title-case controls passed.")
    print("Both release profiles flag digram and Digram with the reference English dictionary.")
    print("Trial flags genuine technical uses too; this is not an accuracy or prevalence test.")

if __name__ == "__main__":
    main()
