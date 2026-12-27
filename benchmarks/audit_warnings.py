#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Draw reproducible, stratified occurrence samples for the paper benchmark."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
import random
import tempfile

from arxiv_sample import metadata, tokenize
from coverage import ROOT, TYPOS, hunspell, cspell

QUOTAS = {"math": 40, "stat": 12, "econ": 8}

def read_records(paths):
    if not paths:
        return metadata()
    rows = []
    for path in paths:
        op = gzip.open if str(path).endswith(".gz") else open
        with op(path, "rt", encoding="utf-8") as f:
            rows.extend(json.loads(line) for line in f)
    return rows

def get_rows(paths):
    rows = {}
    for r in read_records(paths):
        field = (r.get("categories") or r.get("field")).split()[0]
        if field.split(".")[0] not in QUOTAS:
            continue
        if r["id"] in rows:
            raise ValueError("Duplicate arXiv ID " + r["id"])
        rows[r["id"]] = dict(field=field, title=tokenize(r["title"]), abstract=tokenize(r["abstract"]))
    size = sum(len(r[s]) for r in rows.values() for s in ("title", "abstract"))
    distinct = {w for r in rows.values() for s in ("title", "abstract") for w in r[s]}
    if (len(rows), size, len(distinct)) != (1350, 165817, 13352):
        raise ValueError(f"Unexpected benchmark dimensions: {len(rows)}, {size}, {len(distinct)}")
    return rows

def save(path, records, fields=None):
    with path.open("x", encoding="utf-8", newline="") as f:
        table = csv.DictWriter(f, fieldnames=fields or list(records[0]), delimiter="\t", lineterminator="\n")
        table.writeheader()
        table.writerows(records)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metadata-jsonl", nargs="*", type=Path, help="Optional original cached metadata exports")
    p.add_argument("--hunspell", action="store_true")
    p.add_argument("--cspell", type=Path, help="Pinned benchmark node_modules directory")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--private-context", type=Path, help="Optional local context TSV, not for publication")
    p.add_argument("--seed", type=int, default=20261226)
    args = p.parse_args()
    if not (args.hunspell or args.cspell):
        p.error("Select at least one checker")
    rows = get_rows(args.metadata_jsonl)
    occurrences = []
    for pid, r in sorted(rows.items()):
        for section in ("title", "abstract"):
            tokens = r[section]
            for j, token in enumerate(tokens):
                occurrences.append((pid, r["field"], section, j, token))
    words = sorted(set(o[-1] for o in occurrences)) + TYPOS
    assert len(words) == len(set(words))
    flags = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        if args.hunspell:
            flags["hunspell"] = (hunspell(folder, words, "en_US"), hunspell(folder, words, f"en_US,{ROOT / 'en_MATH'}"))
        if args.cspell:
            nm = args.cspell.resolve()
            exe = nm / ".bin/cspell"
            sci = str(nm / "@cspell/dict-scientific-terms-us/cspell-ext.json")
            flags["cspell"] = (cspell(folder, words, exe, [sci]), cspell(folder, words, exe, [sci, str(ROOT / "cspell/standard.json")]))
    groups = defaultdict(list)
    counts = []
    # Scan the original six candidates, including digram (now excluded for evidence reasons).
    trials = {"boundaried", "nome", "coformal", "subjets", "digram", "monus"}
    trial_occ = []
    for engine, (before, after) in flags.items():
        assert set(TYPOS) <= before & after
        before, after = before - set(TYPOS), after - set(TYPOS)
        categories = {"eliminated": before - after, "remaining": before & after, "new": after - before}
        for occurrence in occurrences:
            pid, field, section, index, w = occurrence
            for group, status_words in categories.items():
                if w in status_words:
                    groups[engine, group, field.split(".")[0]].append(occurrence)
            if w.lower() in trials:
                trial_occ.append(dict(engine=engine, paper_id=pid, field=field, section=section, token_index=index,
                                      token=w, before_flag=int(w in before), standard_flag=int(w in after)))
        print(engine, sum(w[-1] in before for w in occurrences), sum(w[-1] in after for w in occurrences))
    sample, context = [], []
    rng = random.Random(args.seed)
    for key, population in sorted(groups.items()):
        engine, outcome, field = key
        size = min(len(population), QUOTAS[field])
        counts.append(dict(engine=engine,outcome=outcome,field=field,population=len(population),sample_size=size))
        for pid, cat, section, j, token in sorted(rng.sample(population,size)):
            sample.append(dict(sample_id=str(len(sample)+1).zfill(3),engine=engine,outcome=outcome,stratum=field,
                               paper_id=pid,category=cat,section=section,token_index=j,token=token,
                               population=len(population),sample_size=size,label="",reason=""))
            toks=rows[pid][section]
            context.append(dict(sample_id=sample[-1]["sample_id"],
                                context=" ".join(toks[max(0,j-6):j]+["["+token+"]"]+toks[j+1:j+7])))
    args.out.mkdir(parents=True, exist_ok=False)
    save(args.out / "sample.tsv", sample)
    save(args.out / "strata.tsv", counts)
    save(args.out / "trial-occurrences.tsv", trial_occ, ["engine","paper_id","field","section","token_index","token","before_flag","standard_flag"])
    if args.private_context:
        save(args.private_context, context)
    print(len(sample), "sampled occurrences; no text snippets written to the public sample file")

if __name__ == "__main__":
    main()
