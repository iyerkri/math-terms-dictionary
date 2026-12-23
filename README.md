# Math Terms Dictionary

An English spelling supplement for **Hunspell**, **Enchant** and **Emacs Jinx**. It adds 8,722 spellings from mathematics, statistics, operations research, economics and theoretical computer science.

Keep your usual English dictionary active. With this supplement, *monotonicity*, *submodularity* and *heteroskedasticity* pass the spell checker. The typo *monotonicitty* still gets an underline.

## Choose a profile

| Profile | Files | What happens to *nimber*? |
|---|---|---|
| **Standard** | [en_MATH.dic](en_MATH.dic) and [en_MATH.aff](en_MATH.aff) | Flagged for review because it is easy to mistype *number* |
| **Permissive** | [en_MATH.dic](permissive/en_MATH.dic) and [en_MATH.aff](permissive/en_MATH.aff) in the permissive directory | Accepted, as in combinatorial game theory |

Start with **Standard** for general academic writing. It flags [12 words](warnings.tsv) and accepts the other 8,710. Both profiles use identical word lists. Only the affix file changes. Neither profile replaces text automatically.

## Quick start

Download the repository ZIP from **Code → Download ZIP**, extract it and open a terminal in the directory containing this README. Alternatively, clone the repository.

~~~sh
git clone https://github.com/iyerkri/math-terms-dictionary.git
cd math-terms-dictionary
~~~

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

## How words qualify

| Type | Spellings | Evidence |
|---|---:|---|
| Terms, derivatives and spelling variants | 6,003 | Three distinct papers for that spelling |
| Names in technical expressions | 2,150 | Technical use in three distinct papers, such as *Lipschitz condition* |
| Regular inflections | 569 | One or two papers for the exact form and at least three for another inflection of the same word |

For example, *covariograms* qualifies with one paper because *covariogram* appears in five. A derived noun or adjective needs three papers of its own. Once a name enters a spelling dictionary, the checker accepts it outside the expression too.

See [sources and methods](SOURCES.md) for the corpus, screening rules and limitations. The [evidence table](terms.tsv) gives counts and sample references. The [plain word list](words.txt) omits the Hunspell flags, so it accepts every entry when used as an allowlist.

## Report an issue or rebuild

[Open an issue](https://github.com/iyerkri/math-terms-dictionary/issues) for a missing term, an incorrect spelling or a typo the dictionary masks. A short usage example and paper links are helpful. For a false acceptance, include the intended word and the profile you used.

See [CONTRIBUTING.md](CONTRIBUTING.md) for build instructions and tests. No build step is needed to use the supplied dictionaries.

## Licensing

The dictionary and project data are a private proposal pending a license choice. No public data license has been applied.

The [MIT License](LICENSE-MIT) covers the build script, tests and software documentation.

The data terms apply only to rights the contributors hold in the original selection, arrangement and annotations. Linked works remain under their own terms. No exclusive rights are claimed in individual words, names or facts.
