#!/bin/sh
# SPDX-License-Identifier: MIT
# Run in a temporary Emacs and Enchant environment using the installed Jinx module.
set -eu
base=$(CDPATH='' cd -P "$(dirname "$0")/.." && pwd)
if [ -z "${JINX_DIR:-}" ]; then
    for folder in "$HOME"/.emacs.d/elpa/jinx-* "${XDG_CONFIG_HOME:-$HOME/.config}"/emacs/elpa/jinx-*; do
        if [ -f "$folder/jinx.el" ] || [ -f "$folder/jinx.elc" ]; then
            JINX_DIR=$folder
        fi
    done
fi
: "${JINX_DIR:?Set JINX_DIR to the Jinx package directory}"
umask 077
scratch=$(mktemp -d "${TMPDIR:-/tmp}/en-math.XXXXXXXX")
scratch=$(CDPATH='' cd -P "$scratch" && pwd)
trap 'rm -rf "$scratch"' EXIT
trap 'exit 1' HUP INT TERM
mkdir "$scratch/jinx"
for f in "$JINX_DIR"/jinx.el "$JINX_DIR"/jinx.elc "$JINX_DIR"/jinx-mod.* "$JINX_DIR"/emacs-module.h; do
    if [ -f "$f" ]; then cp "$f" "$scratch/jinx/"; fi
done
unset EMACSLOADPATH ENCHANT_CONFIG_DIR DICPATH
export HOME="$scratch" XDG_CONFIG_HOME="$scratch/.config" XDG_CACHE_HOME="$scratch/.cache"
export XDG_DATA_HOME="$scratch/.local/share" XDG_STATE_HOME="$scratch/.local/state"
cd "$scratch"
dir="$XDG_CONFIG_HOME/enchant/hunspell"
mkdir -p "$dir"
printf 'en_MATH:hunspell\nen_US:hunspell\n' > "$XDG_CONFIG_HOME/enchant/enchant.ordering"
mkdir math-project
printf '%s\n' '((nil . ((jinx-dir-local-words . "nimber nimbers"))))' > math-project/.dir-locals.el
printf 'number nimber nimbers monotonicitty\n' > math-project/sample.txt
for profile in standard permissive; do
    case "$profile" in
        standard) source_dir=$base ;;
        permissive) source_dir="$base/permissive" ;;
    esac
    cp "$source_dir/en_MATH.aff" "$source_dir/en_MATH.dic" "$dir/"
    export MATH_PROFILE="$profile" MATH_DICTIONARY="$dir/en_MATH.dic"
    emacs -Q --batch -L "$scratch/jinx" -l "$base/tests/check-jinx.el"
done
