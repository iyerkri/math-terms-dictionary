#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Test both CSpell profiles as imports from a separate project."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def words(name):
    return (ROOT / name).read_text(encoding="utf-8").splitlines()


def main():
    cspell = shutil.which("cspell")
    if not cspell:
        raise SystemExit("This optional test needs the cspell executable on PATH.")
    cspell = str(Path(cspell).absolute())
    rows = words("en_MATH.dic")[1:]
    entries = [row.split("/")[0] for row in rows]
    warnings = {row[:-2] for row in rows if row.endswith("/W")}
    names = [row[:-2] for row in rows if row.endswith("/P")]
    possessives = [name + suffix for name in names for suffix in ("'s", "’s")]
    mistakes = {"monotonicitty", "submodularitty", "autoencodder"}
    if words("words.txt") != entries or words("words-standard.txt") != [
        w for w in entries if w not in warnings
    ]:
        raise SystemExit("Plain-text profiles differ from the Hunspell entries.")

    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp)
        folder = project / "math-terms-dictionary"
        shutil.copytree(ROOT / "cspell", folder / "cspell")
        shutil.copyfile(ROOT / "words.txt", folder / "words.txt")
        sample = entries + possessives + ["number", "numbers"] + sorted(mistakes)
        (project / "sample.txt").write_text("\n".join(sample) + "\n", encoding="utf-8")

        def check(profile, exceptions=()):
            config = {
                "version": "0.2",
                "import": [f"./math-terms-dictionary/cspell/{profile}.json"],
                "ignoreWords": list(exceptions),
                "maxNumberOfProblems": len(sample),
                "ignoreRandomStrings": False,
            }
            (project / "cspell.json").write_text(json.dumps(config), encoding="utf-8")
            result = subprocess.run(
                [cspell, "--no-progress", "--no-summary", "--words-only", "sample.txt"],
                cwd=project, capture_output=True, text=True, encoding="utf-8"
            )
            expected = set(mistakes)
            if profile == "standard":
                expected.update(warnings.difference(exceptions))
            actual = set(result.stdout.splitlines())
            if result.returncode != 1 or actual != expected:
                raise SystemExit(f"{profile} exit {result.returncode}, "
                                 f"unexpected differences {sorted(actual ^ expected)[:20]}\n"
                                 + result.stderr)
            print(f"CSpell {profile} passed with {len(exceptions)} local exceptions, "
                  f"{len(entries):,} entries, {len(possessives):,} possessives "
                  f"and {len(mistakes)} typo controls.")

        check("standard")
        check("permissive")
        check("standard", ("nimber", "nimbers"))


if __name__ == "__main__":
    main()
