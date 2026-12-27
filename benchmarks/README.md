# Measuring dictionary coverage

The paper benchmark estimates how many spelling warnings a writer might see. The word-list comparison measures how much vocabulary the supplement adds to CSpell. Neither automated coverage test labels warnings as correct or incorrect. The [v1.0.0 warning audit](audit-v1.0.0/README.md) supplements this with a stratified, context-reviewed sample of warnings and an experimental collision test, updated after the frozen-corpus evidence corrections. The revised dictionary reproduces the same warning counts and sampled warning identities.

## Titles and abstracts

We used all arXiv submissions with primary categories beginning with `math.`, `stat.` or `econ.` among IDs 2610.00001 through 2610.06000. This gave 1,173 mathematics papers, 142 statistics papers and 35 economics papers. These results mostly reflect mathematical writing. A different mix of subjects or full manuscripts could give different results.

Thanks to the authors, [arXiv](https://arxiv.org/) and [ScholarWeave](https://huggingface.co/datasets/scholarweave/arxiv-latex/tree/ec84d740ee21a502ebaa330dc450d777d5b027a8) for the metadata. We used row groups 0–2 of part 49, outside the parts used for [dictionary selection](../SOURCES.md). At the time of the benchmark, the sample had no matches against the 180,306 screening records by arXiv ID, available DOI, normalized title or normalized long abstract. The same work could still appear under different identifiers and different text. The script reproduces the scoring. The overlap check used the full original screening records, which are outside this repository.

[The sampler](arxiv_sample.py) retrieves four checksum-verified byte ranges of the pinned Parquet file, about 12 MB in total. It reads only IDs, categories, titles and abstracts. It normalizes common TeX accents, removes detected formulas, links and commands, and splits hyphenated words. It keeps Latin alphabetic tokens of at least three letters, including names and acronyms, with capitalization preserved. Some markup can survive this heuristic.

[The benchmark](coverage.py) checks each distinct spelling on a separate line in a clean temporary directory. A warning on any part of the line counts once. Weighting each line by its frequency gives 165,817 occurrences across 13,352 distinct spellings. This isolates word recognition from editor settings and document parsers.

| Configuration | Flagged occurrences | Distinct spellings flagged |
|---|---:|---:|
| Hunspell en_US | 9,220 | 3,284 |
| Hunspell en_US + Standard | 2,763 | 1,583 |
| CSpell en-US | 7,490 | 2,734 |
| CSpell en-US + scientific package | 6,285 | 2,335 |
| CSpell en-US + scientific package + Standard | 1,670 | 1,057 |

Adding Standard reduced warnings in 1,173 of 1,350 papers with Hunspell and 1,018 with CSpell plus the scientific package. For example, CSpell with that package flagged all 48 occurrences of *cohomology* and 23 of *nonconvex*. Standard cleared those warnings. Hunspell alone flagged all 32 occurrences of *monotonicity*, which CSpell already recognized. Both checkers already accepted *optimality*. Some remaining warnings concern British spellings, names and acronyms.

## Standard word list

On [the 8,709 standalone Standard spellings](../words-standard.txt), CSpell en-US flagged 8,024. Enabling the scientific package reduced this to 7,246 (83.2% of the list). Adding Standard cleared the remaining 7,246. These spellings were selected for a dictionary supplement, so this comparison cannot estimate how frequently they occur in other writing.

All configurations in both tests flagged the three separate controls *monotonicitty*, *submodularitty* and *autoencodder*. We excluded them from the counts. Three examples cannot establish a typo detection rate. For a broader test of mistakes the dictionary could hide, see the [keyboard simulation](../SOURCES.md#warnings-for-plausible-typos).

## Reproduce the results

From the repository root, use Python with [PyArrow](https://arrow.apache.org/docs/python/) for the paper sample. The reference run used Python 3.14, PyArrow 27.0.0, Hunspell 1.7.6 with Arch Linux [hunspell-en_us](https://archlinux.org/packages/extra/any/hunspell-en_us/) 2026.02.25-1, Node.js 26.15.1 and npm 12.2.3. Other English dictionaries may give different counts.

~~~sh
python3 -m venv build/venv
build/venv/bin/python -m pip install pyarrow==27.0.0
mkdir -p build/benchmark
cp benchmarks/package*.json build/benchmark/
npm ci --prefix build/benchmark --ignore-scripts --no-audit --no-fund
build/venv/bin/python benchmarks/coverage.py --papers --hunspell --cspell build/benchmark/node_modules
~~~

Omit `--papers` to run just the word-list comparison offline after installing the checkers. That comparison needs no PyArrow. Either checker can run alone. For Hunspell alone, omit the npm steps and `--cspell build/benchmark/node_modules`. For CSpell alone, omit `--hunspell`.

The [npm lockfile](package-lock.json) pins CSpell 10.7.0 and [@cspell/dict-scientific-terms-us](https://www.npmjs.com/package/@cspell/dict-scientific-terms-us) 3.1.3. The package enables both its scientific and mathematics dictionaries. The reference Hunspell files have the following SHA-256 digests.

~~~text
9d735348967bd9dd4673b8a0e3ddefd591f296055e13848f8fafaad1879c964d  en_US.aff
9bb5338d7cda1eae537086c232918a5d07935a97ae88d52e3d4c373bed7b745b  en_US.dic
~~~
