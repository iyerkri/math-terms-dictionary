# Math Terms Dictionary for LTeX+

Use [LTeX+](https://ltex-plus.github.io/ltex-plus/) with [language server 19.0.0 or later](https://ltex-plus.github.io/ltex-plus/ltex-ls-plus/changelog.html) for phrase support. The VS Code extension includes this server starting with version 16.0.0.

## Choose one list

| Download | What the file adds |
|---|---|
| [Standard](https://raw.githubusercontent.com/iyerkri/math-terms-dictionary/main/ltex/standard.txt) | 8,710 standalone spellings and 15 phrases containing easily mistyped words. Start here for general use. |
| [Contextual](https://raw.githubusercontent.com/iyerkri/math-terms-dictionary/main/ltex/contextual.txt) | 6,560 standalone spellings, the same 15 phrases and 3,504 expressions and punctuation variants for names. |
| [Permissive](https://raw.githubusercontent.com/iyerkri/math-terms-dictionary/main/words.txt) | All 8,722 standalone spellings, including the 12 that can mask common typos. |

Standard and Contextual accept *nimber addition* while leaving *the nimber of servers* for the spell checker. Contextual also lists *Vickrey auction* without adding *Vickrey* on its own. This can leave valid uses like *Vickrey auctions* underlined. See the [selection rules and evidence](../SOURCES.md#ltex-phrases).

Use **one** profile per language. LTeX+ combines lists, so loading Standard alongside Contextual would allow the names by themselves. LanguageTool or a personal dictionary may already recognize a word. These files can only add accepted spellings.

## VS Code

1. Save the chosen file as `math-terms.txt` inside your paper project's `.vscode/` directory. Keep your own additions in a separate `personal-words.txt` file there. Create it empty if needed.
2. Merge the following into `.vscode/settings.json`. If you already have an `en-US` list, preserve its entries and append `":./math-terms.txt"` after your personal file. For another English locale, use its code in both settings.

~~~json
{
  "ltex.language": "en-US",
  "ltex.dictionary": {
    "en-US": [":./personal-words.txt", ":./math-terms.txt"]
  }
}
~~~

Reload the VS Code window and try the example below. The leading colon tells LTeX+ to read a UTF-8 file. These workspace paths start in `.vscode/`. By default, **Add to dictionary** writes to the first explicit file, so keep a writable personal file first. See [LTeX+ settings and external files](https://ltex-plus.github.io/ltex-plus/vscode-ltex-plus/setting-scopes-files.html).

## Emacs

For [lsp-ltex-plus](https://github.com/ltex-plus/emacs-ltex-plus), save the chosen file as `math-terms.txt` in your Emacs configuration directory (`user-emacs-directory`). Add this to your initialization file before opening your first LTeX+ buffer. It extends your US English list and preserves other languages.

~~~elisp
(with-eval-after-load 'lsp-ltex-plus
  (let ((terms
         (with-temp-buffer
           (let ((coding-system-for-read 'utf-8))
             (insert-file-contents
              (expand-file-name "math-terms.txt" user-emacs-directory)))
           (split-string (buffer-string) "[\r\n]+" t))))
    (setq lsp-ltex-plus-dictionary
          (plist-put lsp-ltex-plus-dictionary :en-US
                     (vconcat
                      (delete-dups
                       (append (plist-get lsp-ltex-plus-dictionary :en-US)
                               terms)))))))
~~~

To switch profiles, replace the file and restart Emacs or its daemon so words from the previous list are cleared. Jinx checks spelling separately through Enchant and continues to use the [Hunspell files](../README.md#emacs-with-jinx-on-linux).

## Try it

With US English and Standard or Contextual, try these sentences in a LaTeX document.

~~~tex
We study nimber addition.
The nimber of servers is four.
The number of servers is four.
The model exhibits submodularity.
The model exhibits submodularitty.
~~~

In a clean setup the second and fifth sentences should have spelling errors. Permissive accepts the second sentence as well. Grammar suggestions are independent.

## Punctuation

Contextual includes forms with an en dash, a single hyphen and the LaTeX double hyphen. LTeX+ 19.0.0 still flags parts of some expressions. In our LaTeX tests, *Gibbard-Satterthwaite theorem* passed, but *Gibbard–Satterthwaite theorem* and `Gibbard--Satterthwaite theorem` triggered a warning on the first name. A possessive such as *Danskin’s theorem* can also trigger a warning. Keep the typography you want and add a local exception for the name if necessary.
