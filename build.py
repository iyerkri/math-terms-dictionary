#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Build a UTF-8 supplement from the screened evidence table. Python 3.9+."""
from pathlib import Path
import argparse
import csv
import io
import json
import re
import unicodedata

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f, delimiter="\t")


def require(test, explanation):
    if not test:
        raise ValueError(explanation)


# Keep the warning policy separate from lexical eligibility and possessive flags.
MIN_RATIO = 500
KEYS = {c: (x + offset, y)
        for y, (row, offset) in enumerate((("qwertyuiop", 0), ("asdfghjkl", .25),
                                           ("zxcvbnm", .75)))
        for x, c in enumerate(row)}


def keyboard_edits(word):
    """One deletion, adjacent transposition, repeated key or nearby key."""
    edits = {}
    for i, c in enumerate(word):
        left, right = word[:i], word[i+1:]
        if len(word) > 3:
            edits[left + right] = "deletion"
        if right and right[0] != c:
            edits[left + right[0] + c + right[1:]] = "transposition"
        edits[left + c + c + right] = "double strike"
        key = c.lower()
        if key in KEYS:
            x, y = KEYS[key]
            for other, (a, b) in KEYS.items():
                if key != other and (x - a)**2 + (y - b)**2 <= 1.6:
                    replacement = other.upper() if c.isupper() else other
                    edits[left + replacement + right] = "nearby key"
    return edits


def tsv(header, rows):
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter="\t", lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return buf.getvalue()


def warning_policy(entries):
    """Use document frequency in one shared corpus for both sides of each pair."""
    counts, baseline = {}, set()
    for r in read("evidence/keyboard-counts.tsv"):
        w = r["word"]
        require(w and w not in counts and w.islower(), "Invalid frequency record " + w)
        counts[w] = int(r["corpus_works"])
        require(counts[w] >= 0, w + " has a negative count")
        if r["prose_sample_works"]:
            require(int(r["prose_sample_works"]) >= 2, "Insufficient source evidence " + w)
            baseline.add(w)
    targets = {w for w in entries if w.islower()}
    require(not targets & baseline, "An ordinary English spelling is in the supplement")
    require(baseline, "Missing English word sample")
    for w in sorted(targets):
        require(counts.get(w, 0) > 0, "Add the corpus document count for " + w)
    pairs, trials = [], 0
    for source in sorted(baseline):
        edits = keyboard_edits(source)
        trials += len(edits)
        for target in sorted(targets.intersection(edits)):
            a, b = counts[source], counts[target]
            pairs.append((source, target, edits[target], a, b))
    pairs.sort(key=lambda r: (-r[3] / r[4], r[0], r[1]))
    triggers = [p for p in pairs if p[3] >= MIN_RATIO * p[4]]
    warn = {p[1] for p in triggers}
    header = ["ordinary_word", "technical_word", "edit", "ordinary_papers",
              "technical_papers", "ratio", "meets_threshold", "flagged_in_standard"]
    def report(pairs_to_print):
        return tsv(header, ([s, t, edit, a, b, f"{a/b:.2f}",
                             "yes" if a >= MIN_RATIO * b else "no",
                             "yes" if t in warn else "no"]
                            for s, t, edit, a, b in pairs_to_print))
    print(f"Checked {trials:,} edits of {len(baseline):,} words. "
          f"{len(warn)} warning words cover {sum(p[1] in warn for p in pairs)} "
          f"of {len(pairs)} lowercase collision pairs.")
    return warn, report(triggers), report(pairs)


def ltex_profiles(entries, warn):
    """Only grant exceptions for full expressions containing a screened spelling."""
    phrases = set()
    for row in read("evidence/ltex-phrases.tsv"):
        word, phrase = row["warning_word"], row["phrase"]
        require(word in warn, "No active spelling warning for " + word)
        require(phrase not in phrases and " " in phrase and
                phrase == " ".join(phrase.split()) and
                unicodedata.normalize("NFC", phrase) == phrase and
                all(c.isalpha() or c in " -’'" for c in phrase) and
                phrase[0].isalpha() and phrase[-1].isalpha() and
                word in re.findall(r"[^\W\d_]+", phrase),
                "Invalid LTeX+ phrase for " + word + ": " + phrase)
        require(row["source"].startswith("https://"), "Missing source for " + phrase)
        phrases.add(phrase)

    names = {w for w, row in entries.items() if row["basis"] == "technical"}
    examples = set()
    for name in names:
        example = entries[name]["example"]
        require(" " in example and example == " ".join(example.split()) and
                example[0].isalpha() and name in re.findall(r"[^\W\d_]+", example),
                "Expected an expression containing " + name)
        # Preserve existing hyphens. Offer the common typed forms of an en dash.
        for dash in ("–", "-", "--"):
            term = example.replace("–", dash)
            examples.update((term, term.replace("’", "'"), term.replace("'", "’")))

    def render(items):
        return "".join(t + "\n" for t in sorted(items, key=lambda t: (t.casefold(), t)))

    standard = (set(entries) - warn) | phrases
    return {
        "ltex/standard.txt": render(standard),
        "ltex/contextual.txt": render((standard - names) | examples),
    }


def build():
    papers = {row["paper_id"]: row for row in read("evidence/papers.tsv")}
    records = list(read("terms.tsv"))
    entries = {row["word"]: row for row in records}
    require(entries and len(entries) == len(records), "Empty or duplicate vocabulary")
    words = sorted(entries, key=lambda w: (w.casefold(), w))
    warn, warning_list, pairs = warning_policy(entries)
    lines = [str(len(words))]
    for w in words:
        row = entries[w]
        require(w.isalpha() and not w.isupper() and unicodedata.normalize("NFC", w) == w, w)
        n, basis = int(row["distinct_works"]), row["basis"]
        require(basis in ("regular", "direct", "technical"), w + " has no evidence rule")
        parent = row["supporting_form"]
        if basis == "regular":
            require(n in (1, 2) and parent in entries, w + " needs a supporting form")
            support = entries[parent]
            require(support["basis"] == "direct" and int(support["distinct_works"]) >= 3,
                    w + " cannot be supported through a chain of exceptions")
        else:
            require(n >= 3 and not parent, w + " needs at least three distinct works")
        name = basis == "technical"
        require(row["rule"] == ("P" if name else "plain"), w + " has an unexpected affix")
        if name:
            require(w in row["example"], w + " needs a technical expression")
        groups = []
        for i in (1, 2, 3):
            ref = row["reference_" + str(i)]
            if not ref:
                continue
            pid, location = ref.split("/")
            require(location in ("abstract", "title", "body") and pid in papers, w + " " + ref)
            source = papers[pid]
            require(source["url"].startswith(("http://", "https://")), pid + " lacks a URL")
            require((location != "body" or source["source"] == "F") and
                    (location != "abstract" or source["source"] != "F"), ref)
            groups.append(source["work_group"])
        require(len(set(groups)) == len(groups) == min(n, 3), w + " needs distinct citations")
        require(not (name and w in warn), w + " needs separate handling for its name flag")
        lines.append(w + ("/P" if name else "/W" if w in warn else ""))
    dictionary = "\n".join(lines) + "\n"
    base_aff = "SET UTF-8\nWARN W\n"
    suffixes = "SFX P N 2\nSFX P 0 's .\nSFX P 0 ’s .\n"
    # Keep the spelling list in one place. Standard adds the same warnings as Hunspell.
    permissive = {
        "version": "0.2",
        "dictionaryDefinitions": [
            {"name": "math-terms", "path": "../words.txt", "addWords": False}
        ],
        "dictionaries": ["math-terms"],
    }
    standard = {
        "version": "0.2",
        "import": ["./permissive.json"],
        "flagWords": sorted(warn),
    }
    return {
        "en_MATH.dic": dictionary,
        "en_MATH.aff": base_aff + "FORBIDWARN\n" + suffixes,
        "permissive/en_MATH.dic": dictionary,
        "permissive/en_MATH.aff": base_aff + suffixes,
        "warnings.tsv": warning_list,
        "evidence/keyboard-pairs.tsv": pairs,
        "words.txt": "\n".join(words) + "\n",
        "words-standard.txt": "".join(w + "\n" for w in words if w not in warn),
        **ltex_profiles(entries, warn),
        "cspell/permissive.json": json.dumps(permissive, indent=2) + "\n",
        "cspell/standard.json": json.dumps(standard, indent=2) + "\n",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write to a new directory. Default checks supplied files.")
    args = parser.parse_args()
    outputs = build()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
    for name, text in outputs.items():
        if args.out:
            (args.out / name).parent.mkdir(parents=True, exist_ok=True)
            (args.out / name).write_bytes(text.encode("utf-8"))
        else:
            require((ROOT / name).read_bytes() == text.encode("utf-8"), "Mismatch in " + name)
    print("Validated", len(outputs["words.txt"].splitlines()), "spellings and their reference groups.")


if __name__ == "__main__":
    main()
