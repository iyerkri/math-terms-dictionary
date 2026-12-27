# Sources and methods

The dictionary draws on 180,306 records grouped into 174,368 works. Thanks to the authors, proceedings editors, publishers, repository maintainers and data curators who made the research available. It covers a sample of the literature. A spelling’s absence can reflect the scope of that sample.

## Find the evidence for a word

Look up a spelling in [terms.tsv](terms.tsv). Each row records the spelling, Hunspell possessive rule, evidence category, work count, supporting form where applicable, approximate subject and up to three references. A name also has an example expression. Words with spelling warnings appear separately in [warnings.tsv](warnings.tsv).

For example, the first reference for *monotonicity* is p000468/abstract. Find p000468 in [evidence/papers.tsv](evidence/papers.tsv) and follow its URL to the paper. The suffix indicates which part of the record contained the word. The evidence table links 25,250 sample citations to the original corpus; the paper table retains 20,390 records, including historical citations. Some URLs point to an issue or conference program when an individual landing page was unavailable.

The source codes in the paper table have the following meanings.

## A · arXiv titles and abstracts

151,596 records from [ScholarWeave, arXiv LaTeX](https://huggingface.co/datasets/scholarweave/arxiv-latex/tree/ec84d740ee21a502ebaa330dc450d777d5b027a8), revision ec84d740ee21a502ebaa330dc450d777d5b027a8. Only metadata columns were read. The selected parquet parts were 7, 9, 11, 14, 17, 20, 23, 27, 29, 35, 38 and 41. The primary category had to begin with math., stat. or econ., or be cs.GT, cs.DS, cs.CC, cs.LG, cs.LO, cs.DM, q-fin.MF or q-fin.EC. For cs.LG the numeric suffix of the arXiv ID had to be divisible by four. This is a sample, with gaps between parts.

## J · journal articles and proceedings

16,402 academic records from earlier paper collection work, including 15,339 with abstracts and 1,063 with titles only. These include 14,059 journal records, 1,102 [COLT](https://proceedings.mlr.press/) records and 1,241 [ACM EC](https://www.sigecom.org/ec/) records. The bibliographic sources include [INFORMS](https://pubsonline.informs.org/), the [Institute of Mathematical Statistics](https://imstat.org/), [IDEAS/RePEc](https://ideas.repec.org/), publisher pages, official proceedings and [DBLP](https://dblp.org/). Journal coverage includes Operations Research, Management Science, Games and Economic Behavior, Journal of Economic Theory, The Annals of Probability, The Annals of Applied Probability and other venues in the [venue table](evidence/venues.tsv). Use the paper URLs for the specific source of each record. Availability of abstracts varies by venue.

## F · mathematical prose

12,308 records drawn from [The Common Pile, arXiv Papers](https://huggingface.co/datasets/common-pile/arxiv_papers). Credit to Nikhil Kandpal et al., [The Common Pile v0.1](https://arxiv.org/abs/2506.05209), 2025, and the original authors. The first three shards contained 44,559 documents. Text was screened using available subject metadata, mathematical classification and theorem or proof markers, and quantitative subject phrases. This identified 13,656 candidate papers. The final body screen excluded 1,348 records labeled CC BY-SA. The remaining body records were labeled CC BY 4.0, CC BY 3.0, CC0 or public domain upstream. These labels are reported as supplied and apply only to this source. Subjects inferred from document text can be inaccurate. The body scan was limited to the first 210,000 characters per record.

## Screening

1. Group records using arXiv identifiers, DOIs, sufficiently long normalized titles and identical long abstracts. Count a work once per spelling. Preprints and publications with substantially different metadata can still be double counted. Common titles can also cause unrelated papers to be grouped together.
2. Normalize Unicode, remove detected links, formatting commands and mathematics, split hyphenated compounds and extract alphabetic tokens of at least three letters. Identify spellings missing from the US English dictionary using Hunspell 1.7.6. This produced 103,753 candidate forms before frequency and context screening.
3. Use contextual and editorial checks to select technical words. A spelling needs at least three distinct papers, with the regular inflection exception below. Ordinary terms can also occur with an initial capital. Keep spelling variants and diacritics distinct.
4. Require technical use of name components in at least three papers, using nearby words such as a mathematical head noun or a co-name. Author mentions alone do not qualify. The example illustrates intended usage. A spell checker cannot enforce that context. Only names get the /P flag, which permits possessives with straight and curly apostrophes.
5. Allow an independently observed regular inflection with one or two papers when another form of the same word has at least three. No pooling of counts or chains of exceptions. Derived words, alternative spellings, irregular plurals and unclear grammatical relationships still need three papers of their own.

The initial vocabulary was generated from the academic sample and frozen before a comparison with an earlier glossary-based prototype. Only spellings in the frozen academic selection that passed the screening rules enter this edition. Comparison-only additions and the prototype’s glossary records are excluded. Thanks to the contributors to [Wikipedia](https://en.wikipedia.org/) and [Wiktionary](https://en.wiktionary.org/), whose work informed the prototype. The [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) terms for that earlier material remain unchanged.

Selection and verification used automated tools and AI-assisted editorial review. The checks can miss technical uses and admit false positives. [build.py](build.py) reproduces the dictionary from the screened tables and validates their internal consistency. Repeating the mining and editorial decisions would also require the original source access and judgments.

## Targeted corpus recheck

Following the v1.0.0 collision audit, we rescanned the cached tokenized
records of all 180,306 original records (174,368 work groups) for
`digram`, `nome`, `simples`, `subjet` and `subjets`. The
[summary](evidence/corpus-recheck.tsv) preserves the former counts and
citations; [the work-level review](evidence/corpus-recheck-works.tsv)
identifies every matched work group, the original source, and the
editorial judgment. No original paper text is redistributed. All
replacement references are from the frozen sample; no supplemental works
were added. The count in the evidence table for these terms is the count
of eligible works after this targeted contextual review. The regular
inflection rule applies to `subjets`, supported by `subjet`.
`digram` is a legitimate term in other contexts, but its eight original
matches appear to be errors for `diagram`, so it is excluded for now.

The case-insensitive keyboard frequency counts remain the historical
raw counts, which include out-of-scope usages and misspellings; both
sides of a collision still use the same corpus and counting method.
We have not rescanned the entire vocabulary for contextual errors.
Future external evidence can inform a separately defined, systematic
corpus expansion rather than ad hoc exceptions to this edition.

## Warnings for plausible typos

The English baseline comprises 6,833 lowercase words accepted by US English and used in at least two of [124 sampled papers](evidence/prose-sample.tsv). For each word, the builder tries a deletion, a repeated key, an adjacent transposition or a nearby-key substitution. The US QWERTY model offsets rows by 0, 0.25 and 0.75 key widths. Neighboring keys have squared distance at most 1.6. Deletions are tested only for words longer than three letters.

The builder compares the resulting spellings with the dictionary. For each match it divides the number of papers containing the English spelling by the number containing the technical spelling. Both counts come from the same 174,368-work sample. This comparison ignores case, so acronyms can also contribute. For example, *ket* has 32 lexical matches, while the case-insensitive count of 33 includes one instance of KET as an acronym. The two columns of [keyboard counts](evidence/keyboard-counts.tsv) refer to the main corpus and the smaller prose sample respectively. A blank in the second column indicates a word outside the English baseline.

A technical spelling gets /W if any pair reaches a ratio of 500 or greater, calculated before rounding. Both profiles declare WARN W. Standard also specifies FORBIDWARN. See the [Hunspell affix manual](https://github.com/hunspell/hunspell/blob/master/man/hunspell.5) and [Jinx documentation](https://github.com/minad/jinx).

The same warning set supplies CSpell’s `flagWords` for Standard and determines which words to omit from the Standard plain-text list. The Permissive CSpell profile reads the complete `words.txt` list. Standard imports that profile and adds the warnings.

In 385,754 simulated lowercase edits, Permissive accepts 75 pairs that US English flags. Standard accepts 60. (v1.0.0 accepted 76 and 61, respectively; removing digram eliminates one pair.) The 12 warning words cover 15 pairs because *ket* can arise from four different source words. The [full table](evidence/keyboard-pairs.tsv) distinguishes pairs that trigger a warning from others caught by the same flag. These unweighted simulations illustrate the trade-off. Actual typing errors depend on the writer and keyboard.

## LTeX+ phrases

The [15 phrase exceptions](evidence/ltex-phrases.tsv) show specific uses of the 12 warning spellings. Each row links to a paper illustrating the expression. For example, see [Bertram](https://arxiv.org/html/2501.04412v2) for *nimber addition* and *nimber multiplication*. The exceptions add no new standalone spellings. We omitted *nimber theory* because it could hide a typo for *number theory*.

Standard adds these expressions to [the 8,709-word list](words-standard.txt). Contextual removes the 2,150 standalone names and uses their examples in [terms.tsv](terms.tsv). The examples give 1,990 distinct expressions. Including variants with straight or curly apostrophes and replacing en dashes with single or double hyphens yields 3,504 distinct strings. This leaves 6,559 individual words and 3,519 phrases. No new plural or possessive forms are inferred.

The paper threshold applies to the original spelling. The exact expressions illustrate usage and need not each occur in three papers. The [LTeX+ guide](ltex/README.md) describes how other dictionaries and punctuation can affect the result.
