# Math Terms Dictionary

An English spelling supplement for **Hunspell**, **Enchant**, **Emacs Jinx**, **CSpell** and **LTeX+**, also available as **plain text**. It adds 8,721 spellings from mathematics, statistics, operations research, economics and theoretical computer science.

[Data under CC BY 4.0 · Code under MIT](LICENSE.md) · [Coverage benchmark](#coverage-benchmark)

Keep your usual English dictionary active. With this supplement, *monotonicity*, *submodularity* and *heteroskedasticity* pass the spell checker. The typo *monotonicitty* still gets an underline.

## Choose a profile

| Format | Standard | Permissive |
|---|---|---|
| [Hunspell](#hunspell) and [Emacs Jinx](#emacs-with-jinx-on-linux) | [en_MATH.dic](en_MATH.dic) + [en_MATH.aff](en_MATH.aff) | [en_MATH.dic](permissive/en_MATH.dic) + [en_MATH.aff](permissive/en_MATH.aff) |
| [CSpell](#cspell) | [standard.json](cspell/standard.json) | [permissive.json](cspell/permissive.json) |
| [LTeX+](#ltex) | [standard.txt](ltex/standard.txt) | [words.txt](words.txt) |
| [Plain text](#plain-text) | [words-standard.txt](words-standard.txt) · 8,709 spellings | [words.txt](words.txt) · 8,721 spellings |

Start with **Standard** for general academic writing. It leaves [12 technical words](warnings.tsv) out of the standalone list because they are easy to type by mistake. Hunspell and CSpell flag these spellings. With plain text or LTeX+, the underlying checker may already accept them. For example, *nimber* is a valid term in combinatorial game theory, but you may have meant *number*. **Permissive** accepts all 8,721 spellings. Neither profile replaces text automatically.

[Download the ZIP](https://github.com/iyerkri/math-terms-dictionary/archive/refs/heads/main.zip) and extract it, or clone the repository.

~~~sh
git clone https://github.com/iyerkri/math-terms-dictionary.git
~~~

## Plain text

Download [words-standard.txt](https://raw.githubusercontent.com/iyerkri/math-terms-dictionary/main/words-standard.txt) or [words.txt](https://raw.githubusercontent.com/iyerkri/math-terms-dictionary/main/words.txt) for any tool that accepts a UTF-8 word list. Each line contains one spelling with its original capitalization. There is no header, word count or affix syntax.

Plain text can only add spellings. The Standard list omits the 12 warning words, so another active dictionary can still accept them.

## CSpell

Place the extracted or cloned folder alongside your project's `cspell.json` and name the folder `math-terms-dictionary`. If you only need CSpell, keep the `cspell/` directory with **both** JSON files and the top-level `words.txt` together in that folder.

Use this project configuration, or append the path to your existing [CSpell imports](https://cspell.org/configuration/properties/#import).

~~~json
{
  "version": "0.2",
  "import": ["./math-terms-dictionary/cspell/standard.json"]
}
~~~

Switch to `permissive.json` to allow all 12 warning words. To allow just *nimber* and *nimbers* for one project, keep Standard and add `"ignoreWords": ["nimber", "nimbers"]` to your project configuration.

With the CSpell CLI installed, try the following from the directory containing `cspell.json`.

~~~sh
printf '%s\n' number nimber monotonicity monotonicitty | cspell --words-only stdin
~~~

Standard reports *nimber* and *monotonicitty*. Permissive reports only *monotonicitty*. CSpell uses its own capitalization rules and honors project settings.

## LTeX+

With language server 19.0.0 or later, **Standard** accepts *nimber addition* while leaving *the nimber of servers* for the spell checker. A third profile, [Contextual](ltex/contextual.txt), also limits names to selected expressions such as *Vickrey auction*. **Permissive** accepts the full vocabulary as individual words.

[Set up LTeX+ in VS Code or Emacs](ltex/README.md) and try the sample sentences. Load one profile at a time.

## Hunspell

Open a terminal in the repository directory. Both Hunspell profiles use identical word lists. Only the affix file changes.

With Hunspell and its US English dictionary installed, run this check without changing any settings.

~~~sh
printf '%s\n' number nimber monotonicity monotonicitty |
  hunspell -i UTF-8 -d "en_US,$PWD/en_MATH" -l
~~~

Standard should print *nimber* and *monotonicitty*. To try Permissive, replace `$PWD/en_MATH` with `$PWD/permissive/en_MATH`. Only *monotonicitty* should remain. Other active dictionaries or personal word lists may affect the results.

To list potential errors in a LaTeX manuscript, point Hunspell at its location.

~~~sh
hunspell -i UTF-8 -d "en_US,$PWD/en_MATH" -t -l /path/to/manuscript.tex
~~~

## Emacs with Jinx on Linux

[Jinx](https://github.com/minad/jinx) needs Enchant 2 with the Hunspell provider. Keep your English dictionary and the supplement enabled together.

1. In the extracted directory, choose the profile you want. For Standard, run the following in a shell. The commands prompt before overwriting files. If you already have an en_MATH installation, back up both files outside the dictionary directory first.

   ~~~sh
   dest="${XDG_CONFIG_HOME:-$HOME/.config}/enchant/hunspell"
   mkdir -p "$dest"
   cp -i en_MATH.aff en_MATH.dic "$dest/"
   ~~~

   For Permissive, run those commands from the permissive subdirectory instead.

2. In the Enchant configuration directory, normally `~/.config/enchant/`, add the following line to `enchant.ordering` or update the existing line for `en_MATH`. Preserve your settings for other languages.

   ~~~text
   en_MATH:hunspell
   ~~~

3. Add the supplement to your Jinx language list. For example, to use US English alongside `en_MATH`, put this in your Emacs configuration.

   ~~~elisp
   (setq jinx-languages "en_US en_MATH")
   ~~~

4. Restart Emacs or its daemon to reload the dictionaries. With Jinx enabled, try the words from the quick start in a text buffer.

If you use *nimber* deliberately, run **M-x jinx-correct** on it and select the file or directory option. To accept both forms throughout one project, a new `.dir-locals.el` can contain the following.

~~~elisp
((nil . ((jinx-dir-local-words . "nimber nimbers"))))
~~~

If the file already exists, merge the setting with your existing entries. Reopen the buffer to load the project settings.

## Coverage benchmark

We tested the titles and abstracts of **1,350 arXiv papers** from October 2026, held out from dictionary selection. The sample spans mathematics (1,173 papers), statistics (142) and economics (35). Each repeated occurrence counts separately.

| Spell checker | Warnings before | With Standard | Reduction |
|---|---:|---:|---:|
| Hunspell en_US | 9,220 | 2,763 | **70.0%** |
| CSpell en-US with scientific and mathematics dictionaries | 6,285 | 1,670 | **73.4%** |

For example, adding Standard cleared all 32 Hunspell warnings for *monotonicity*. Fewer warnings can also mean missed typos. All configurations still flagged *monotonicitty*, *submodularitty* and *autoencodder* in a separate check. A [warning quality audit](benchmarks/audit-v1.0.0/README.md) examined 120 sampled eliminated and 120 remaining warnings; no apparent typo was identified among the eliminated examples. This is an exploratory, partially human-reviewed sample, not a typo-detection-rate estimate.

On the dictionary’s own 8,709 Standard spellings, CSpell with the scientific package flagged 7,246 (83.2%) before adding the supplement and none afterward. [See the methods, versions and reproduction steps](benchmarks/README.md) or [check which typos the dictionary can hide](SOURCES.md#warnings-for-plausible-typos).

## How words qualify

| Type | Spellings | Evidence |
|---|---:|---|
| Terms, derivatives and spelling variants | 6,001 | Three distinct papers for that spelling |
| Names in technical expressions | 2,150 | Technical use in three distinct papers, such as *Lipschitz condition* |
| Regular inflections | 570 | One or two papers for the exact form and at least three for another inflection of the same word |

For example, *covariograms* qualifies with one paper because *covariogram* appears in five. A derived noun or adjective needs three papers of its own. Profiles that list names as individual words accept them outside the expression too. The LTeX+ Contextual profile lists expressions instead.

See [sources and methods](SOURCES.md) for the corpus, screening rules and limitations. The [evidence table](terms.tsv) gives counts and sample references.

## Report an issue or rebuild

[Open an issue](https://github.com/iyerkri/math-terms-dictionary/issues) for a missing term, an incorrect spelling or a typo the dictionary masks. A short usage example and paper links are helpful. For a false acceptance, include the intended word and the profile you used.

See [CONTRIBUTING.md](CONTRIBUTING.md) for build instructions and tests. No build step is needed to use the supplied dictionaries.

## Acknowledgments

This dictionary was developed with extensive assistance from OpenAI’s ChatGPT, including corpus mining, terminology screening, software development, testing, and documentation. Special thanks to GPT-6.3 Astra.

## Licensing

The dictionary data, including Hunspell, CSpell, LTeX+ and plain-text versions, are licensed under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). The build script, tests and software documentation use the [MIT License](LICENSES/MIT.txt).

See [licensing and suggested credit](LICENSE.md) for attribution and scope.
