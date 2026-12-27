# Contributing

A [GitHub issue](https://github.com/iyerkri/math-terms-dictionary/issues) is enough to suggest a change.

- For a proposed addition, give the exact spelling, a short example and links to independent papers. For this edition, eligibility is evaluated using the frozen screening corpus; outside works can inform future systematic corpus expansion, but do not by themselves qualify a spelling for inclusion. For a name, identify the technical expression in each paper. An author credit alone does not qualify.
- For a regular inflection, identify the supporting spelling. One paper must use the proposed form and at least three must use its supporting form. Avoid chains of exceptions.
- For a typo that slips through, give both words and the dictionary profile. Check whether the English dictionary already accepts the typo.
- Use freely shareable examples. Omit unpublished manuscripts, personal word lists and copied passages.

## Validate the supplied files

From the repository root, run the following. Python 3.9 or newer is sufficient for the first two commands. The builder works offline and uses the standard library.

~~~sh
python3 build.py
python3 build.py --out rebuilt
python3 tests/check-profiles.py
python3 tests/check-collision-trial.py
sh tests/check-jinx.sh
python3 tests/check-cspell.py
python3 tests/check-ltex.py
~~~

The first command checks the evidence and compares the generated files with the checked-in files byte for byte. The second creates a new directory and refuses to overwrite one that already exists. The profile test needs Hunspell and en_US. The optional Jinx test uses a temporary Emacs configuration, Enchant with the Hunspell provider and an installed Jinx package. Set JINX_DIR to the package directory if discovery fails. The test checks both profiles, possessives, typo controls and a project-local exception.

The collision trial checks five candidate warning spellings in a temporary Hunspell dictionary and verifies that the evidence-based removal of digram is effective with the reference English dictionary. It does not change the published warning policy. See the [warning audit](benchmarks/audit-v1.0.0/README.md).

The optional CSpell test requires the `cspell` CLI on your PATH. It imports the supplied profiles from a temporary project, checks every spelling and name possessive, and verifies the plain-text lists and local exceptions. It has been tested with CSpell 10.7.0.

The optional LTeX+ test needs `ltex-cli-plus` from [LTeX+ LS](https://github.com/ltex-plus/ltex-ls-plus/releases) 19.0.0 or later on your PATH. It loads the lists into temporary client configurations and checks LaTeX spelling diagnostics with local US English. It tests the checker independently of any editor. One sentence contains both a valid and an accidental occurrence of *nimber*.

To change an LTeX+ warning exception, edit [evidence/ltex-phrases.tsv](evidence/ltex-phrases.tsv). Keep the exact warning spelling in a specific technical phrase and include a source link. Consider which mistakes the proposed exception could hide. Name expressions come from the example column in [terms.tsv](terms.tsv).

## Prepare a change

1. Update [terms.tsv](terms.tsv) and [evidence/papers.tsv](evidence/papers.tsv). Reuse an existing paper ID where possible. Assign the same work group to records for different versions of one paper. Reference a record as its paper ID followed by /title, /abstract or /body, according to the section that contains the spelling.
2. For a lowercase spelling, update [evidence/keyboard-counts.tsv](evidence/keyboard-counts.tsv) with its case-insensitive document count in the screening corpus. Leave the prose-sample count blank for words outside that English sample. If you lack the corpus or a verified count, file an issue with the paper references.
3. Generate a new output directory with **python3 build.py --out rebuilt**. Inspect its files before replacing the corresponding files in the repository. The outputs are both Hunspell pairs, both JSON files in `cspell/`, both word lists in `ltex/`, `words.txt`, `words-standard.txt`, `warnings.tsv` and `evidence/keyboard-pairs.tsv`.
4. Run the validation commands again, choosing a fresh output directory or skipping the second command. Include the evidence and regenerated outputs together.

For targeted corpus corrections, preserve the old evidence and document the reviewed work groups, as in [the corpus recheck](evidence/corpus-recheck.tsv). Keep eligible technical-use counts distinct from the historical case-insensitive keyboard counts. The build checks recorded counts, reference groups, spelling flags and the keyboard rule. The contributor and reviewer check technical meaning and grammar.

Please submit only work you have the right to contribute. Contributions follow the [project licensing terms](LICENSE.md), with CC BY 4.0 for the data and MIT for the code and documentation.

## Prepare release archives

Run the profile tests above and [recheck coverage](benchmarks/README.md) before updating the published numbers. To package a release such as v1.0.0, use a new output directory.

~~~sh
python3 tools/release.py v1.0.0 --out build/v1.0.0
(cd build/v1.0.0 && sha256sum -c SHA256SUMS)
~~~

The script validates the checked-in files and builds separate ZIPs for Hunspell, CSpell, LTeX+ and plain text. Each includes instructions and license notices. The version determines the filenames and documentation links. Creating archives is local. Publish the ZIPs and `SHA256SUMS` together with the matching Git tag when ready.
