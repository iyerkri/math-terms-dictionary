#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Validate the dictionary and create four reproducible ZIPs plus SHA256SUMS."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "math-terms-dictionary"
GITHUB = f"https://github.com/iyerkri/{PROJECT}"
BUNDLES = {
    "hunspell": (["Hunspell", "Emacs with Jinx on Linux"],
                 ["en_MATH.aff", "en_MATH.dic", "permissive/en_MATH.aff", "permissive/en_MATH.dic"]),
    "cspell": (["CSpell"], ["cspell/standard.json", "cspell/permissive.json", "words.txt"]),
    "ltex": (["LTeX+"], ["ltex/standard.txt", "ltex/contextual.txt", "words.txt", "ltex/README.md"]),
    "plain-text": (["Plain text"], ["words-standard.txt", "words.txt"]),
}


def document(path, version):
    """Use bundled word lists and link to the tagged repository for other formats and evidence."""
    doc = (ROOT / path).read_text(encoding="utf-8")
    raw = f"https://raw.githubusercontent.com/iyerkri/{PROJECT}/main/"
    ref = f"{GITHUB}/blob/{version}/"
    if path == "README.md":
        doc = doc.replace("Download [words-standard.txt]", "Use [words-standard.txt]")
        doc = doc.replace("the repository directory", "the extracted directory")
    if path == "ltex/README.md":
        doc = doc.replace("| Download |", "| File |")
        doc = doc.replace(raw + "ltex/", "").replace(raw, "../")
        doc = doc.replace("](../README.md#", f"]({ref}README.md#")
    return (doc.replace(raw, "")
               .replace("](../SOURCES.md", f"]({ref}SOURCES.md")
               .replace("](SOURCES.md", f"]({ref}SOURCES.md"))


def bundle(version, headings, paths):
    # Keep installation snippets in sync with the tested, full README.
    sections = {s.splitlines()[0]: "## " + s.strip()
                for s in re.split(r"^## ", document("README.md", version), flags=re.M)[1:]}
    guide = "\n\n".join(sections[h] for h in headings)
    readme = f"""# Math Terms Dictionary {version}

Keep your usual English dictionary enabled. Start with **Standard** for general writing.

{guide}

[Full documentation]({GITHUB}/tree/{version}) · [Licensing and attribution](LICENSE.md)
"""
    files = {"README.md": readme.encode("utf-8")}
    for path in [*paths, "LICENSE.md", "LICENSES/CC-BY-4.0.txt", "LICENSES/MIT.txt"]:
        files[path] = (document(path, version).encode("utf-8") if path.endswith(".md")
                       else (ROOT / path).read_bytes())
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="Release tag, e.g. v1.0.0")
    parser.add_argument("--out", required=True, type=Path, help="New output directory")
    args = parser.parse_args()
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", args.version):
        parser.error("Expected a tag such as v1.0.0")
    if args.out.exists():
        parser.error(f"Output directory already exists: {args.out}")

    subprocess.run([sys.executable, str(ROOT / "build.py")], check=True)
    args.out.mkdir(parents=True)
    checksums = []
    for name, (headings, paths) in sorted(BUNDLES.items()):
        files = bundle(args.version, headings, paths)
        target = args.out / f"{PROJECT}-{name}-{args.version}.zip"
        # Fixed timestamps (ZipInfo default), permissions and order. Store without
        # compression so that the bytes also stay identical across zlib versions.
        with ZipFile(target, "x") as archive:
            for path, data in sorted(files.items()):
                member = ZipInfo(f"{PROJECT}/{path}")
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                archive.writestr(member, data)
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        checksums.append(f"{digest}  {target.name}\n")
    (args.out / "SHA256SUMS").write_bytes("".join(checksums).encode("ascii"))
    print(f"Wrote {len(checksums)} archives and SHA256SUMS in {args.out}")


if __name__ == "__main__":
    main()
