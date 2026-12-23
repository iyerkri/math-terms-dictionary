;;; check-jinx.el --- Exercise the dictionary with Jinx  -*- lexical-binding: t; -*-
;; SPDX-License-Identifier: MIT

(require 'jinx)
(setq jinx-languages "en_US en_MATH")
(setq enable-local-variables :safe)

(defun math-test-read-entries ()
  "Return pairs of spellings and flags from the test dictionary."
  (with-temp-buffer
    (let ((coding-system-for-read 'utf-8))
      (insert-file-contents (getenv "MATH_DICTIONARY")))
    (let ((n (read (current-buffer)))
          (words nil))
      (forward-line 1)
      (while (not (eobp))
        (let ((line (buffer-substring-no-properties (point) (line-end-position))))
          (push (split-string line "/") words))
        (forward-line 1))
      (unless (= (length words) n) (error "Incorrect dictionary count"))
      words)))

(defun math-test-marked ()
  "Run Jinx synchronously and collect the underlined strings."
  (jinx--check-region (point-min) (point-max))
  (let (hits)
    (dolist (overlay (overlays-in (point-min) (point-max)))
      (when (eq (overlay-get overlay 'category) 'jinx-overlay)
        (push (buffer-substring-no-properties
               (overlay-start overlay) (overlay-end overlay)) hits)))
    (sort hits #'string<)))

(let* ((profile (getenv "MATH_PROFILE"))
       (entries (math-test-read-entries))
       (bad (list "monotonicitty" "submodularitty" "autoencodder"))
       (good (list "number" "numbers" "let" "ordinary" "hail" "horde")))
  (dolist (entry entries)
    (let ((word (car entry)) (flag (cadr entry)))
      (if (and (equal flag "W") (equal profile "standard"))
          (push word bad)
        (push word good))
      (when (equal flag "P")
        (push (concat word "'s") good)
        (push (concat word "’s") good))))
  (with-temp-buffer
    (text-mode)
    (jinx-mode 1)
    (unless (= (length jinx--dicts) 2) (error "Check Enchant's en_US and en_MATH providers"))
    (dolist (w good)
      (unless (jinx--word-valid-p w) (error "Unexpected rejection of %s" w))
      (insert w "\n"))
    (dolist (w bad)
      (when (jinx--word-valid-p w) (error "Unexpected acceptance of %s" w))
      (insert w "\n"))
    (unless (equal (math-test-marked) (sort (copy-sequence bad) #'string<))
      (error "Unexpected Jinx overlays for %s" profile)))
  (with-current-buffer (find-file-noselect (expand-file-name "math-project/sample.txt"))
    (jinx-mode 1)
    (unless (equal (math-test-marked) '("monotonicitty"))
      (error "Jinx project-local exception failed")))
  (princ (format "%s passed with %d entries, %d accepted forms and %d flags\n"
                 profile (length entries) (length good) (length bad))))
