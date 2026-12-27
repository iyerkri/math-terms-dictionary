# Warning quality audit — v1.0.0

This audit supplements the [published coverage benchmark](../README.md), using
the same held-out 1,350-paper arXiv sample (165,817 token occurrences, 13,352
distinct spellings) and the same reference Hunspell and CSpell configurations.
CSpell includes its scientific package both before and after adding Standard.
The original occurrence counts are reproduced with the corrected dictionary (one spelling removed): Hunspell 9,220 → 2,763;
CSpell 6,285 → 1,670. Neither checker generated new warnings in this sample.

## Method

For each engine and outcome (warning eliminated by Standard or warning
remaining with Standard), draw without replacement 40 mathematics, 12
statistics, and 8 economics occurrences (or the entire stratum if smaller).
The seed is 20261226. Each occurrence is identified by paper ID, section, and
zero-based position among normalized tokens in that section. We reviewed a
short surrounding context, consulting the source text for ambiguous cases.
The same occurrence can be selected for both engines; the 240 labels are
not 240 independent observations or necessarily distinct words. Initial
labels were assigned by an AI-assisted review, followed by
partial human review of ten occurrences: seven labels were agreed, two
were revised, and one classification was deferred (literal *liminf*,
retained as mathematical notation rather than a tokenization artifact).
This was a targeted editorial review, not an independent random
validation of the AI labels. No paper passages are redistributed here.

- [sample.tsv](sample.tsv): 240 labeled occurrences, including rationale.
- [strata.tsv](strata.tsv): population and sample sizes for each stratum.
- [human-review.tsv](human-review.tsv): the ten human-reviewed observations and their resolutions; no other observation is represented as human-reviewed.
- [trial-occurrences.tsv](trial-occurrences.tsv): exhaustive occurrence scan
  of the six original candidate collision spellings in the benchmark, including both engines.

### Results (unweighted sample counts)

| Label | Hunspell eliminated | CSpell eliminated | Hunspell remaining | CSpell remaining |
|---|---:|---:|---:|---:|
| Technical vocabulary | 35 | 38 | 5 | 8 |
| Technical name or eponym | 25 | 20 | 7 | 11 |
| Author name or citation | 0 | 2 | 15 | 18 |
| English spelling variant | 0 | 0 | 6 | 4 |
| Acronym, abbreviation or identifier | 0 | 0 | 24 | 17 |
| General or nonmath vocabulary | 0 | 0 | 1 | 0 |
| Notation, bibliographic abbreviation or parser artifact | 0 | 0 | 2 | 1 |
| Apparent typo | 0 | 0 | 0 | 1 |
| Uncertain | 0 | 0 | 0 | 0 |
| **Total** | **60** | **60** | **60** | **60** |

All 120 sampled eliminated warnings appear to be legitimate spellings in
context. Two CSpell cases were author credits rather than eponym uses.
The single clear typo among sampled remaining warnings is *exlusively* (CSpell).
Names and abbreviations/identifiers together account for 46 and 46 of the
remaining CSpell and Hunspell samples respectively when including
technical names. Raw sample proportions should not be extrapolated to the
population: fields were deliberately oversampled relative to their sizes.
For example, weighting each stratum by its population/sample size gives
about 9% for CSpell and 10% for Hunspell of remaining warnings labeled
non-eponym technical vocabulary in context, or about 32% and 24%,
respectively, if eponyms are included. Technical usage in an occurrence
does not itself establish eligibility under the corpus selection rules.
These are exploratory estimates, not measured typo-detection rates or a
claim of complete dictionary coverage.

The non-name vocabulary candidates comprise *counterfactuals, covariates,
underrings, vorticities, metanetworks, rollouts, multipolar, advected,
pseudovariance, Yangian, Indecisions,* and *anticuspon*. These are leads
for evidence collection,
not approved additions: one benchmark occurrence does not establish the
three-work rule, spelling-family policy, or incremental value. In particular,
avoid adding words from the held-out benchmark and then claiming improved
performance on that same sample as independent validation.

## Experimental collision warnings

The v1.0.0 audit identified six candidate warning targets covering seven
of the 61 remaining simulated collision pairs. A subsequent recheck of
the frozen corpus found that *digram* fails the existing selection
criteria and removed it from both dictionary profiles. See the
[corpus recheck](../../evidence/corpus-recheck.tsv) for this decision and
the evidence changes for *nome, simples, subjet,* and *subjets*.
There are now 60 remaining simulated collision pairs.
The [trial fixtures](../../tests/collision-trial.tsv) cover six of them,
with five distinct targets: *boundaried, nome, coformal, subjets,* and
*monus*. No new warning words have been adopted. The [trial test](../../tests/check-collision-trial.py)
applies Hunspell's warning flag only in a temporary dictionary and compares
the resulting isolated-word behavior against the English baseline and the
revised profiles without modifying either of them. The accompanying original example sentences
illustrate genuine uses and plausible mistakes; the checker does not
distinguish these contexts. All detectable controls pass with the reference
English dictionary. Title-case *Nome* is already accepted as a proper name
by that baseline. The test does not evaluate experimental CSpell or LTeX+
policies, and the trial is not a new supported profile.

The complete benchmark contains only one occurrence of the six original targets:
an elliptic *nome* in [arXiv:2610.00179](https://arxiv.org/abs/2610.00179),
a genuine mathematical use. Hunspell alone flags it; Standard currently
clears it. The trial would restore that warning. CSpell plus its scientific
package already accepts it without Standard. The other five original targets, including *digram*, are absent from
this benchmark. Neither coverage totals nor the identities of the 240
sampled warning occurrences change after removing *digram*. Thus the
benchmark offers no empirical evidence
that the new flags would catch real typos. The five remaining proposed
warnings would reduce the simulated
collision count from 60 to 54 pairs, not an empirical error rate, and would
also penalize correct uses. The released warning set remains unchanged.
Review the candidates with real user reports or a separate typo benchmark
before revisiting that choice.

## Reproduce the sample

Follow the dependency instructions in [the benchmark README](../README.md).
Use the corrected dictionary or v1.0.0 to regenerate the same sample; the labels are
editorial annotations, not output of the script.

~~~sh
build/venv/bin/python benchmarks/audit_warnings.py \
  --hunspell --cspell build/benchmark/node_modules \
  --out build/warning-audit
python3 tests/check-collision-trial.py
~~~

The audit retrieves the same pinned metadata via the original sampler.
An optional `--metadata-jsonl` argument takes the original metadata exports
for offline use. An optional `--private-context` path writes local token
contexts for review; do not commit or redistribute that file. The reference
audit was run against the cached original data, with source byte ranges
previously checksum-verified, and reproduced the original sample dimensions
and checker totals. Different checker versions, case handling, tokenization,
or corpora can produce different results.
